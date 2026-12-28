"""Automated tests for v2.8.0: Morphology B Core Views & Dart<->Python SHA-256 Upload Parity."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from ba_agent import __version__
from ba_agent.compliance.privacy_guard import anonymize_identifier
from ba_agent.desktop.app_host import DesktopAppConfig, EmbeddedFastAPIServer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FLUTTER_APP_DIR = PROJECT_ROOT / "flutter_app"
FLUTTER_BAT = Path(r"D:\dev\flutter\bin\flutter.bat")
DART_BAT = Path(r"D:\dev\flutter\bin\dart.bat")


def _flutter_env_v280() -> dict[str, str]:
    env = os.environ.copy()
    env["PUB_CACHE"] = r"D:\dev\flutter\.pub-cache"
    return env


def test_tc_mob_074_flutter_three_core_views_analyze_and_widget_tests() -> None:
    """TC-MOB-074: Verify Cockpit, Advisor Chat & PII Wizard views pass analyze + widget tests."""
    for rel in (
        "lib/utils/local_pii_redactor.dart",
        "lib/widgets/executive_charts.dart",
        "lib/views/cockpit_view.dart",
        "lib/views/advisor_chat_view.dart",
        "lib/views/pii_import_wizard_view.dart",
        "bin/redacted_upload_probe.dart",
    ):
        assert (FLUTTER_APP_DIR / rel).exists(), f"Missing v2.8.0 Flutter file: {rel}"

    an = subprocess.run(
        ["cmd", "/c", str(FLUTTER_BAT), "analyze", "--no-pub"],
        cwd=FLUTTER_APP_DIR,
        env=_flutter_env_v280(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
        check=False,
    )
    assert an.returncode == 0 and "No issues found!" in an.stdout, f"analyze failed:\n{an.stdout}\n{an.stderr}"

    tst = subprocess.run(
        ["cmd", "/c", str(FLUTTER_BAT), "test", "--no-pub"],
        cwd=FLUTTER_APP_DIR,
        env=_flutter_env_v280(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )
    assert tst.returncode == 0 and "All tests passed!" in tst.stdout, f"test failed:\n{tst.stdout}\n{tst.stderr}"


def test_tc_mob_075_dart_python_sha256_parity_and_redacted_csv_upload(tmp_path: Path) -> None:
    """TC-MOB-075: Dart SHA-256 matches Python verbatim and locally redacted CSV passes FastAPI Zero-PII."""
    expected_python_digest = anonymize_identifier("13800138000")
    cfg = DesktopAppConfig(
        port=0,
        workspace_dir=tmp_path / "ws_mob_upload",
        api_version=__version__,
    )
    with EmbeddedFastAPIServer(cfg) as srv:
        proc = subprocess.run(
            ["cmd", "/c", str(DART_BAT), "run", "bin/redacted_upload_probe.dart", srv.base_url],
            cwd=FLUTTER_APP_DIR,
            env=_flutter_env_v280(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
        assert proc.returncode == 0, f"Dart upload probe failed:\n{proc.stdout}\n{proc.stderr}"
        assert "[DART_REDACTED_UPLOAD_OK]" in proc.stdout
        assert f"sha256_sample={expected_python_digest}" in proc.stdout
        assert "uploaded=true" in proc.stdout
        assert "rows=2" in proc.stdout
