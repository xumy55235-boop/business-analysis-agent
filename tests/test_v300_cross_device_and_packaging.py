"""Automated tests for v3.0.0 (Gen-3 Milestone):
Morphology A <-> Morphology B Cross-Device Sync, 4-Format Verified Downloads,
and Native Android APK + Dual-Morphology Packaging Verification.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import zipfile
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from ba_agent import __version__
from ba_agent.desktop.app_host import DesktopAppConfig, EmbeddedFastAPIServer
from ba_agent.server.api import create_app

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FLUTTER_APP_DIR = PROJECT_ROOT / "flutter_app"
DART_BAT = Path(r"D:\dev\flutter\bin\dart.bat")


def _flutter_env_v300() -> dict[str, str]:
    env = os.environ.copy()
    env["PUB_CACHE"] = r"D:\dev\flutter\.pub-cache"
    return env


def test_tc_xdev_076_morphology_a_to_b_sqlite_session_sync_and_lan_discovery(tmp_path: Path) -> None:
    """TC-XDEV-076: Verify /system/discovery, /sync-bundle fingerprint & /exports listing."""
    app = create_app(workspace_dir=tmp_path / "ws_sync_api", api_version=__version__)
    client = TestClient(app)

    disc = client.get("/api/v1/system/discovery")
    assert disc.status_code == 200
    disc_data = disc.json()
    assert disc_data["version"] == __version__
    assert disc_data["zero_pii_redline"] is True
    assert "127.0.0.1" in disc_data["lan_ipv4_addresses"]
    assert disc_data["android_emulator_host"] == "10.0.2.2"

    # Morphology A creates session, loads demo, and pins a chart
    s_resp = client.post(
        "/api/v1/sessions",
        json={"title": "形态A桌面端发起的跨端会话", "industry_domain": "visual_anomaly_radar"},
    )
    assert s_resp.status_code == 200
    sid = s_resp.json()["session_id"]

    assert client.post(f"/api/v1/sessions/{sid}/load-demo", json={"demo_id": "store_anomaly_radar"}).status_code == 200
    pin_resp = client.post(
        f"/api/v1/sessions/{sid}/pinned-charts/add",
        json={
            "chart_id": "morph_a_store_scatter",
            "chart_type": "store_scatter",
            "title": "形态A钉选：180店竞争散点图",
            "figure_json": '{"data":[],"layout":{"title":"Store Scatter"}}',
            "insights": ["6家CRITICAL门店"],
        },
    )
    assert pin_resp.status_code == 200

    snap1 = client.get(f"/api/v1/sessions/{sid}/sync-bundle")
    assert snap1.status_code == 200
    b1 = snap1.json()
    assert len(b1["sync_fingerprint"]) == 64
    assert b1["counts"]["tables"] == 1
    assert b1["counts"]["pinned_charts"] == 1

    # Morphology B triggers exports -> sync_fingerprint advances & /exports lists downloadable files
    exp_resp = client.post(
        f"/api/v1/sessions/{sid}/exports",
        json={"title": "跨端同步交付包", "include_pdf": False, "offline_plotlyjs": False},
    )
    assert exp_resp.status_code == 200
    exp_list = client.get(f"/api/v1/sessions/{sid}/exports")
    assert exp_list.status_code == 200
    exports = exp_list.json()["exports"]
    assert len(exports) == 3
    assert {e["format_name"] for e in exports} == {"html", "pptx", "excel"}
    assert all(e["download_url"].startswith("/api/v1/exports/") for e in exports)

    snap2 = client.get(f"/api/v1/sessions/{sid}/sync-bundle").json()
    assert snap2["sync_fingerprint"] != b1["sync_fingerprint"]
    assert snap2["counts"]["exports"] == 3


def test_tc_xdev_077_live_dart_python_bidirectional_sync_and_sha256_export_download(
    tmp_path: Path,
) -> None:
    """TC-XDEV-077: Live Morphology A (Python) <-> Morphology B (Dart) sync + byte-level SHA-256 download."""
    cfg = DesktopAppConfig(
        port=0,
        workspace_dir=tmp_path / "ws_bidirectional",
        api_version=__version__,
    )
    dl_dir = tmp_path / "dart_downloads"
    with EmbeddedFastAPIServer(cfg) as srv:
        # Morphology A creates session, loads What-If PnL demo, and pins a Tornado chart
        s_data = httpx.post(
            f"{srv.base_url}/api/v1/sessions",
            json={"title": "双端互通实测会话", "industry_domain": "what_if_semantic_simulation"},
            timeout=10.0,
        ).json()
        sid = s_data["session_id"]
        httpx.post(
            f"{srv.base_url}/api/v1/sessions/{sid}/load-demo",
            json={"demo_id": "what_if_pnl"},
            timeout=10.0,
        ).raise_for_status()
        httpx.post(
            f"{srv.base_url}/api/v1/sessions/{sid}/pinned-charts/add",
            json={
                "chart_id": "morph_a_tornado_v300",
                "chart_type": "sensitivity_tornado",
                "title": "Morphology A 桌面端龙卷风敏感性图",
                "figure_json": '{"data":[],"layout":{"title":"Tornado"}}',
                "insights": ["单价敏感度排名第一"],
            },
            timeout=10.0,
        ).raise_for_status()

        # Morphology B (Dart runtime) connects, verifies pin, adds mobile pin, generates & downloads exports
        proc = subprocess.run(
            ["cmd", "/c", str(DART_BAT), "run", "bin/cross_device_sync_probe.dart", srv.base_url, sid, str(dl_dir)],
            cwd=FLUTTER_APP_DIR,
            env=_flutter_env_v300(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
            check=False,
        )
        assert proc.returncode == 0, f"Dart cross-device probe failed:\n{proc.stdout}\n{proc.stderr}"
        assert "[DART_CROSS_SYNC_OK]" in proc.stdout
        assert "before_pins=1" in proc.stdout
        assert "after_pins=2" in proc.stdout
        assert "fingerprint_changed=true" in proc.stdout

        # Verify downloaded files actually exist on disk
        downloaded_files = list(dl_dir.glob("*"))
        assert len(downloaded_files) >= 3
        assert {".html", ".pptx", ".xlsx"} <= {p.suffix.lower() for p in downloaded_files}

        # Morphology A reads back the shared SQLite session -> sees Morphology B's pin & exports!
        back_sync = httpx.get(f"{srv.base_url}/api/v1/sessions/{sid}/sync-bundle", timeout=10.0).json()
        pin_ids = {p["chart_id"] for p in back_sync["pinned_charts"]}
        assert {"morph_a_tornado_v300", "mob_b_waterfall_v300"} <= pin_ids
        assert back_sync["counts"]["exports"] >= 3


def test_tc_pkg_078_native_apk_and_dual_morphology_release_packaging_verification() -> None:
    """TC-PKG-078: Verify AndroidManifest LAN permissions, build script, and compiled APK manifest/archive."""
    manifest_xml = (FLUTTER_APP_DIR / "android" / "app" / "src" / "main" / "AndroidManifest.xml").read_text(
        encoding="utf-8"
    )
    assert "android.permission.INTERNET" in manifest_xml
    assert 'android:usesCleartextTraffic="true"' in manifest_xml
    assert 'android:label="BA-Agent Studio"' in manifest_xml

    pkg_script = PROJECT_ROOT / "scripts" / "build_release_apps.ps1"
    assert pkg_script.exists()

    build_manifest_path = FLUTTER_APP_DIR / "build_manifest_v3.0.0.json"
    assert build_manifest_path.exists(), "Missing build_manifest_v3.0.0.json — run scripts/build_release_apps.ps1"
    manifest = json.loads(build_manifest_path.read_text(encoding="utf-8-sig"))
    assert manifest["version"] == "3.0.0"
    assert manifest["android_apk"]["built"] is True
    assert manifest["android_apk"]["size_bytes"] > 5_000_000
    assert len(manifest["android_apk"]["sha256"]) == 64
    assert manifest["windows_desktop"]["morphology_a_pywebview_ready"] is True

    # When local release APK is present on disk, cryptographically verify SHA-256 & APK ZIP contents
    apk_path = PROJECT_ROOT.parent / "releases" / manifest["android_apk"]["filename"]
    if apk_path.exists():
        digest = hashlib.sha256(apk_path.read_bytes()).hexdigest()
        assert digest == manifest["android_apk"]["sha256"]
        with zipfile.ZipFile(apk_path, "r") as zf:
            names = set(zf.namelist())
            assert "AndroidManifest.xml" in names
            assert "classes.dex" in names
            assert any(n.endswith("libflutter.so") for n in names)
