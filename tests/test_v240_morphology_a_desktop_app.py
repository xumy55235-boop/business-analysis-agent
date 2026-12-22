"""Automated tests for v2.4.0: Morphology A Windows PyWebView Desktop App & Launcher."""

from __future__ import annotations

import subprocess
from pathlib import Path

import httpx

from ba_agent import __version__
from ba_agent.desktop.app_host import (
    DesktopAppConfig,
    DesktopBridgeAPI,
    EmbeddedFastAPIServer,
    _desktop_is_port_open,
    launch_desktop_app,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_tc_dsk_068_embedded_server_auto_port_and_clean_release(tmp_path: Path) -> None:
    """TC-DSK-068: Verify EmbeddedFastAPIServer binds free port, serves UI, and releases port cleanly."""
    cfg = DesktopAppConfig(
        port=0,
        workspace_dir=tmp_path / "ws_dsk",
        api_version=__version__,
    )
    with EmbeddedFastAPIServer(cfg) as srv:
        assert srv.is_running is True
        assert srv.port > 0
        assert srv.health_snapshot["status"] == "ok"
        assert srv.health_snapshot["version"] == __version__
        assert _desktop_is_port_open(cfg.host, srv.port) is True

        ui_r = httpx.get(f"{srv.base_url}/", timeout=5.0)
        assert ui_r.status_code == 200 and "BA-Agent Studio" in ui_r.text
        bound_port = srv.port

    # After context exit, background thread stopped & TCP port completely released
    assert _desktop_is_port_open(cfg.host, bound_port) is False


def test_tc_dsk_069_pywebview_dry_run_and_native_export_save_bridge(tmp_path: Path) -> None:
    """TC-DSK-069: Verify PyWebView runtime availability, dry-run closure & DesktopBridgeAPI file save."""
    cfg = DesktopAppConfig(
        port=0,
        workspace_dir=tmp_path / "ws_bridge",
        api_version=__version__,
    )
    report = launch_desktop_app(cfg, dry_run=True)
    assert report["mode"] == "dry_run"
    assert report["health_status"] == "ok"
    assert report["version"] == __version__
    assert report["ui_ready"] is True
    assert report["offline_plotly_ready"] is True
    assert report["pywebview_available"] is True
    assert report["pywebview_version"] is not None
    assert report["server_stopped_cleanly"] is True

    # Exercise DesktopBridgeAPI native export save flow
    with EmbeddedFastAPIServer(cfg) as srv:
        bridge = DesktopBridgeAPI(srv)
        info = bridge.get_desktop_runtime_info()
        assert info["mode"] == "pywebview_desktop"
        assert info["pywebview_version"] is not None

        sess = httpx.post(
            f"{srv.base_url}/api/v1/sessions",
            json={"title": "桌面保存桥测试"},
            timeout=5.0,
        ).json()
        sid = sess["session_id"]
        exp = httpx.post(
            f"{srv.base_url}/api/v1/sessions/{sid}/exports",
            json={"include_pdf": False, "offline_plotlyjs": False},
            timeout=20.0,
        ).json()
        excel_item = next(e for e in exp["exports"] if e["format_name"] == "excel")

        dest_xlsx = tmp_path / "user_saved" / "executive_model.xlsx"
        saved = bridge.save_export_with_native_dialog(
            excel_item["export_id"],
            target_path=dest_xlsx,
        )
        assert saved["saved"] is True and saved["cancelled"] is False
        assert dest_xlsx.exists() and dest_xlsx.read_bytes().startswith(b"PK")
        assert saved["sha256"] == excel_item["sha256"]


def test_tc_dsk_070_one_click_launcher_ps1_and_bat_dry_run(tmp_path: Path) -> None:
    """TC-DSK-070: Execute real PowerShell launcher -DryRun and verify .bat double-click wrapper."""
    ps1 = PROJECT_ROOT / "scripts" / "launch_desktop_app.ps1"
    bat = PROJECT_ROOT / "启动商业分析智能体_桌面版.bat"
    assert ps1.exists()
    assert bat.exists()
    assert "launch_desktop_app.ps1" in bat.read_text(encoding="utf-8")

    proc = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ps1),
            "-DryRun",
            "-WorkspaceDir",
            str(tmp_path / "launcher_ws"),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=45,
        check=False,
    )
    assert proc.returncode == 0, f"Launcher failed:\nSTDOUT:{proc.stdout}\nSTDERR:{proc.stderr}"
    assert "[DESKTOP_DRY_RUN_OK]" in proc.stdout
    assert "ui_ready=True" in proc.stdout
    assert "plotly_ready=True" in proc.stdout
    assert "server_stopped_cleanly=True" in proc.stdout
