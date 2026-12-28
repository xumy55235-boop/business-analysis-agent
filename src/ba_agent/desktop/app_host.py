"""Morphology A Desktop Wrapper: PyWebView Windows Native Window App Host (v2.4.0).

Embeds the shared FastAPI SSE/WebSocket backend inside a managed daemon thread,
binds an available localhost port automatically, exposes a native Windows file-save
JS-to-Python bridge (`DesktopBridgeAPI`), launches a chrome-free Edge WebView2
(`pywebview`) native desktop window, and cleanly terminates the backend server
with verified port release as soon as the window closes.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import os
import platform
import shutil
import socket
import threading
import time
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self

import httpx
import uvicorn

from ba_agent.export.deliverables import DEFAULT_PLAYWRIGHT_BROWSERS_DIR
from ba_agent.server.api import create_app


def _desktop_find_free_port(host: str = "127.0.0.1") -> int:
    """Ask the OS for an unused ephemeral localhost TCP port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def _desktop_is_port_open(host: str, port: int, *, timeout: float = 0.25) -> bool:
    """Return True if a TCP listener is currently accepting connections on host:port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def _desktop_get_pywebview_version() -> str | None:
    try:
        return importlib.metadata.version("pywebview")
    except importlib.metadata.PackageNotFoundError:
        return None


@dataclass(frozen=True)
class DesktopAppConfig:
    """Configuration for launching the Morphology A native desktop window App."""

    title: str = "BA-Agent Studio — 综合性商业分析智能体桌面版 (v3.0.0)"
    host: str = "127.0.0.1"
    port: int = 0
    width: int = 1440
    height: int = 920
    min_width: int = 1100
    min_height: int = 720
    workspace_dir: Path = Path("D:/dev/ba_agent_workspace")
    api_version: str = "3.0.0"
    open_devtools: bool = False
    prefer_gui: str = "edgechromium"
    startup_timeout_s: float = 15.0


class EmbeddedFastAPIServer:
    """Managed background Uvicorn thread serving the Morphology A FastAPI application."""

    def __init__(self, config: DesktopAppConfig) -> None:
        self.config = config
        self.port: int = config.port if config.port > 0 else _desktop_find_free_port(config.host)
        self.base_url: str = f"http://{config.host}:{self.port}"
        self.app = create_app(workspace_dir=config.workspace_dir, api_version=config.api_version)
        self._server: uvicorn.Server | None = None
        self._thread: threading.Thread | None = None
        self.health_snapshot: dict[str, Any] = {}

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive() and self._server and self._server.started)

    def start(self) -> dict[str, Any]:
        """Start Uvicorn in a daemon thread and block until /api/v1/health responds 200 OK."""
        if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and DEFAULT_PLAYWRIGHT_BROWSERS_DIR.exists():
            os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(DEFAULT_PLAYWRIGHT_BROWSERS_DIR)

        uv_config = uvicorn.Config(
            self.app,
            host=self.config.host,
            port=self.port,
            log_level="error",
        )
        self._server = uvicorn.Server(uv_config)
        self._thread = threading.Thread(
            target=self._server.run,
            name=f"ba-agent-fastapi-{self.port}",
            daemon=True,
        )
        self._thread.start()

        deadline = time.time() + self.config.startup_timeout_s
        last_err: str = ""
        while time.time() < deadline:
            if self._server.started:
                try:
                    resp = httpx.get(f"{self.base_url}/api/v1/health", timeout=1.5)
                    if resp.status_code == 200:
                        self.health_snapshot = resp.json()
                        return self.health_snapshot
                except Exception as exc:  # noqa: BLE001
                    last_err = str(exc)
            time.sleep(0.05)

        self.stop()
        raise RuntimeError(
            f"Embedded FastAPI server failed to start on {self.base_url} within "
            f"{self.config.startup_timeout_s}s ({last_err})."
        )

    def stop(self, *, join_timeout_s: float = 5.0) -> bool:
        """Signal Uvicorn to exit gracefully and confirm the local TCP port is released."""
        if self._server is not None:
            self._server.should_exit = True
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=join_timeout_s)
        deadline = time.time() + 3.0
        while time.time() < deadline and _desktop_is_port_open(self.config.host, self.port):
            time.sleep(0.05)
        return not _desktop_is_port_open(self.config.host, self.port)

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.stop()


class DesktopBridgeAPI:
    """JS-to-Python native desktop bridge exposed to PyWebView (`window.pywebview.api`)."""

    def __init__(self, server: EmbeddedFastAPIServer) -> None:
        self._server = server
        self._window: Any = None

    def attach_window(self, window: Any) -> None:
        self._window = window

    def get_desktop_runtime_info(self) -> dict[str, Any]:
        return {
            "mode": "pywebview_desktop",
            "version": self._server.config.api_version,
            "base_url": self._server.base_url,
            "workspace_dir": str(self._server.config.workspace_dir),
            "pywebview_version": _desktop_get_pywebview_version(),
            "platform": platform.platform(),
        }

    def save_export_with_native_dialog(
        self,
        export_id: str,
        *,
        suggested_filename: str | None = None,
        target_path: str | Path | None = None,
    ) -> dict[str, Any]:
        """Save a generated deliverable via Windows native Save-As dialog (or explicit target_path)."""
        meta = self._server.app.state.store.get_export(export_id)
        src_path = Path(meta["file_path"])
        if not src_path.exists():
            raise FileNotFoundError(f"Export artifact missing on disk: {src_path}")

        dest_path: Path | None = Path(target_path) if target_path else None
        if dest_path is None:
            if self._window is None:
                raise RuntimeError("No native desktop window attached and no target_path provided.")
            import webview

            save_dialog = getattr(getattr(webview, "FileDialog", None), "SAVE", None) or getattr(
                webview, "SAVE_DIALOG", 20
            )
            chosen = self._window.create_file_dialog(
                save_dialog,
                save_filename=suggested_filename or src_path.name,
            )
            if not chosen:
                return {"saved": False, "cancelled": True, "export_id": export_id}
            dest_path = Path(chosen[0] if isinstance(chosen, (list, tuple)) else str(chosen))

        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, dest_path)
        return {
            "saved": True,
            "cancelled": False,
            "export_id": export_id,
            "format_name": meta["format_name"],
            "destination_path": str(dest_path),
            "size_bytes": dest_path.stat().st_size,
            "sha256": meta["sha256"],
        }


def launch_desktop_app(
    config: DesktopAppConfig | None = None,
    *,
    dry_run: bool = False,
    browser_fallback: bool = False,
) -> dict[str, Any]:
    """Launch Morphology A as a standalone Windows PyWebView desktop window App.

    Args:
        config: Desktop window & embedded server configuration.
        dry_run: If True, boots embedded server, verifies health/UI/Plotly/PyWebView
            readiness, tears down cleanly, and returns a diagnostic report without
            blocking on a GUI event loop (used by automated tests & CLI health checks).
        browser_fallback: If True and PyWebView is unavailable, opens the system browser.
    """
    cfg = config or DesktopAppConfig()
    pywebview_ver = _desktop_get_pywebview_version()

    server = EmbeddedFastAPIServer(cfg)
    health = server.start()
    bridge = DesktopBridgeAPI(server)
    report: dict[str, Any] = {}

    try:
        ui_resp = httpx.get(f"{server.base_url}/", timeout=5.0)
        js_resp = httpx.get(f"{server.base_url}/api/v1/assets/plotly.min.js", timeout=10.0)
        ui_ok = ui_resp.status_code == 200 and "BA-Agent Studio" in ui_resp.text
        plotly_ok = js_resp.status_code == 200 and len(js_resp.content) > 1_000_000

        if dry_run:
            report = {
                "mode": "dry_run",
                "title": cfg.title,
                "base_url": server.base_url,
                "port": server.port,
                "health_status": health.get("status"),
                "version": health.get("version"),
                "ui_ready": ui_ok,
                "offline_plotly_ready": plotly_ok,
                "pywebview_available": pywebview_ver is not None,
                "pywebview_version": pywebview_ver,
                "window_size": [cfg.width, cfg.height],
                "server_stopped_cleanly": False,
            }
        elif pywebview_ver is not None and not browser_fallback:
            import webview

            win = webview.create_window(
                title=cfg.title,
                url=server.base_url,
                js_api=bridge,
                width=cfg.width,
                height=cfg.height,
                min_size=(cfg.min_width, cfg.min_height),
                confirm_close=False,
            )
            bridge.attach_window(win)
            webview.start(gui=cfg.prefer_gui, debug=cfg.open_devtools)
            report = {
                "mode": "pywebview_desktop",
                "title": cfg.title,
                "base_url": server.base_url,
                "pywebview_version": pywebview_ver,
                "server_stopped_cleanly": False,
            }
        else:
            webbrowser.open(server.base_url)
            print(f"[BA-Agent Studio] Running at {server.base_url} (Press Ctrl+C to stop)")
            try:
                while True:
                    time.sleep(0.5)
            except KeyboardInterrupt:
                pass
            report = {
                "mode": "browser_fallback",
                "base_url": server.base_url,
                "server_stopped_cleanly": False,
            }
    finally:
        port_released = server.stop()
        report["server_stopped_cleanly"] = port_released

    return report


def _desktop_cli_main() -> None:
    parser = argparse.ArgumentParser(description="Launch BA-Agent Studio Morphology A Desktop App")
    parser.add_argument("--port", type=int, default=0, help="Local port (0 = auto free port)")
    parser.add_argument(
        "--workspace",
        type=str,
        default="D:/dev/ba_agent_workspace",
        help="Persistent SQLite/Parquet workspace directory",
    )
    parser.add_argument("--dry-run", action="store_true", help="Verify startup/UI/shutdown without opening GUI")
    parser.add_argument("--browser-fallback", action="store_true", help="Open in default browser instead of PyWebView")
    parser.add_argument("--devtools", action="store_true", help="Enable WebView2 developer tools")
    args = parser.parse_args()

    cfg = DesktopAppConfig(
        port=args.port,
        workspace_dir=Path(args.workspace),
        open_devtools=args.devtools,
    )
    if args.dry_run:
        res = launch_desktop_app(cfg, dry_run=True)
        print(
            f"[DESKTOP_DRY_RUN_OK] version={res['version']} port={res['port']} ui_ready={res['ui_ready']} "
            f"plotly_ready={res['offline_plotly_ready']} pywebview={res['pywebview_version']} "
            f"server_stopped_cleanly={res['server_stopped_cleanly']}"
        )
        return

    launch_desktop_app(cfg, dry_run=False, browser_fallback=args.browser_fallback)


__all__ = [
    "DesktopAppConfig",
    "DesktopBridgeAPI",
    "EmbeddedFastAPIServer",
    "launch_desktop_app",
]
