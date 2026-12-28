"""Automated tests for v2.6.0: Morphology B Flutter 3.50 Client & Live Dart<->Python SSE Handshake."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from ba_agent import __version__
from ba_agent.desktop.app_host import DesktopAppConfig, EmbeddedFastAPIServer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FLUTTER_APP_DIR = PROJECT_ROOT / "flutter_app"
FLUTTER_BAT = Path(r"D:\dev\flutter\bin\flutter.bat")
DART_BAT = Path(r"D:\dev\flutter\bin\dart.bat")


def _flutter_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PUB_CACHE"] = r"D:\dev\flutter\.pub-cache"
    return env


def test_tc_flt_071_flutter_structure_platforms_and_static_analyze() -> None:
    """TC-FLT-071: Verify Flutter 3.50 Windows+Android scaffold & zero-issue `flutter analyze`."""
    assert FLUTTER_BAT.exists(), f"Missing Flutter SDK at {FLUTTER_BAT}"
    for rel in (
        "pubspec.yaml",
        "windows/CMakeLists.txt",
        "android/build.gradle.kts",
        "lib/main.dart",
        "lib/theme/executive_theme.dart",
        "lib/models/agent_models.dart",
        "lib/services/api_stream_client.dart",
        "lib/state/workbench_controller.dart",
        "bin/sse_handshake.dart",
    ):
        assert (FLUTTER_APP_DIR / rel).exists(), f"Missing expected Flutter artifact: {rel}"

    proc = subprocess.run(
        ["cmd", "/c", str(FLUTTER_BAT), "analyze", "--no-pub"],
        cwd=FLUTTER_APP_DIR,
        env=_flutter_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
        check=False,
    )
    assert proc.returncode == 0, f"flutter analyze failed:\n{proc.stdout}\n{proc.stderr}"
    assert "No issues found!" in proc.stdout


def test_tc_flt_072_flutter_unit_and_widget_tests_pass() -> None:
    """TC-FLT-072: Execute real `flutter test` covering SSE parser, HTTP client & Widget shell."""
    proc = subprocess.run(
        ["cmd", "/c", str(FLUTTER_BAT), "test", "--no-pub"],
        cwd=FLUTTER_APP_DIR,
        env=_flutter_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )
    assert proc.returncode == 0, f"flutter test failed:\n{proc.stdout}\n{proc.stderr}"
    assert "All tests passed!" in proc.stdout


def test_tc_flt_073_live_python_fastapi_to_dart_sse_client_handshake(tmp_path: Path) -> None:
    """TC-FLT-073: Real Dart BaAgentApiClient consumes live Python FastAPI REST + SSE stream."""
    cfg = DesktopAppConfig(
        port=0,
        workspace_dir=tmp_path / "ws_dart_live",
        api_version=__version__,
    )
    with EmbeddedFastAPIServer(cfg) as srv:
        proc = subprocess.run(
            ["cmd", "/c", str(DART_BAT), "run", "bin/sse_handshake.dart", srv.base_url],
            cwd=FLUTTER_APP_DIR,
            env=_flutter_env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
        assert proc.returncode == 0, f"Dart handshake failed:\n{proc.stdout}\n{proc.stderr}"
        assert "[DART_SSE_HANDSHAKE_OK]" in proc.stdout
        assert f"version={__version__}" in proc.stdout
        assert "verdict=AUDIT_PASSED" in proc.stdout
        for ev in ("plan", "hygiene", "code", "stdout", "audit", "chart", "report", "done"):
            assert ev in proc.stdout
