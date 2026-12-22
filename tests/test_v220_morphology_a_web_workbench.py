"""Automated tests for v2.2.0: Morphology A Three-Pane Web Workbench (with Playwright E2E)."""

from __future__ import annotations

import os
import socket
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import uvicorn
from fastapi.testclient import TestClient

from ba_agent import __version__
from ba_agent.export.deliverables import DEFAULT_PLAYWRIGHT_BROWSERS_DIR
from ba_agent.server.api import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@contextmanager
def _run_live_uvicorn(workspace_dir: Path) -> Iterator[str]:
    port = _find_free_port()
    app = create_app(workspace_dir=workspace_dir, api_version=__version__)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10.0
    while not server.started and time.time() < deadline:
        time.sleep(0.05)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)


def test_tc_web_062_three_pane_html_offline_plotly_and_model_config(tmp_path: Path) -> None:
    """TC-WEB-062: Verify /, /workbench, offline plotly.min.js asset & /config/models."""
    app = create_app(workspace_dir=tmp_path / "ws_ui", api_version=__version__)
    client = TestClient(app)

    for route in ("/", "/workbench"):
        r = client.get(route)
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]
        html = r.text
        for marker in (
            "pane-left",
            "pane-center",
            "pane-right",
            "btn-theme-toggle",
            "pii-modal",
            "btn-confirm-redact",
            "btn-export-all",
            "/api/v1/assets/plotly.min.js",
        ):
            assert marker in html, f"Missing UI landmark '{marker}'"

    js_res = client.get("/api/v1/assets/plotly.min.js")
    assert js_res.status_code == 200 and len(js_res.content) > 1_000_000

    cfg = client.get("/api/v1/config/models").json()
    assert cfg["planner_model"].startswith("gemini-4")
    assert cfg["coder_model"].startswith("gemini-4")
    assert isinstance(cfg["gemini_api_key_configured"], bool)


def test_tc_web_063_playwright_e2e_theme_demo_sse_code_and_plotly(tmp_path: Path) -> None:
    """TC-WEB-063: Playwright Chromium E2E test of dark/light theme, demo load, SSE stream & Plotly SVG."""
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and DEFAULT_PLAYWRIGHT_BROWSERS_DIR.exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(DEFAULT_PLAYWRIGHT_BROWSERS_DIR)

    from playwright.sync_api import sync_playwright

    with _run_live_uvicorn(tmp_path / "ws_e2e_stream") as base_url, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(base_url, wait_until="load")
            page.wait_for_selector(".demo-item", timeout=10_000)

            # 1. Verify theme toggle switches light -> dark -> light
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "light"
            page.click("#btn-theme-toggle")
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "dark"
            page.click("#btn-theme-toggle")
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "light"

            # 2. Load store_anomaly_radar demo capsule
            page.click('.demo-item[data-demo-id="store_anomaly_radar"]')
            page.wait_for_function(
                "document.getElementById('table-pills').textContent.includes('store_kpi_radar')",
                timeout=10_000,
            )

            # 3. Click Send -> real SSE stream -> transparent code + AUDIT_PASSED + real Plotly SVG
            page.click("#btn-send")
            page.wait_for_selector(".js-plotly-plot", timeout=20_000)
            page.wait_for_function(
                "document.getElementById('chat-feed').textContent.includes('AUDIT_PASSED')",
                timeout=20_000,
            )
            assert page.locator("pre.code-block").count() >= 1
            assert page.locator(".js-plotly-plot svg.main-svg").count() >= 1

            # 4. Switch right pane tabs to check metrics & report preview
            page.click('.tab-btn[data-tab="metrics"]')
            assert page.locator("#kpi-grid .kpi-tile").count() >= 1
            page.click('.tab-btn[data-tab="report"]')
            assert len(page.locator("#report-preview").inner_text().strip()) > 30
        finally:
            browser.close()


def test_tc_web_064_playwright_e2e_pii_modal_redaction_and_exports(tmp_path: Path) -> None:
    """TC-WEB-064: Playwright E2E test of PII upload modal, one-click SHA-256 redaction & 4-format export."""
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and DEFAULT_PLAYWRIGHT_BROWSERS_DIR.exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(DEFAULT_PLAYWRIGHT_BROWSERS_DIR)

    dirty_csv = tmp_path / "dirty_members.csv"
    dirty_csv.write_text(
        "order_id,phone,email,net_amount\n"
        "M001,13800138000,user1@example.com,42.5\n"
        "M002,13911112222,user2@example.com,58.0\n",
        encoding="utf-8",
    )

    from playwright.sync_api import sync_playwright

    with _run_live_uvicorn(tmp_path / "ws_e2e_pii") as base_url, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(base_url, wait_until="load")
            page.wait_for_selector(".demo-item", timeout=10_000)

            # 1. Upload raw PII CSV -> triggers #pii-modal interception (no raw phone echoed)
            page.set_input_files("#file-input", str(dirty_csv))
            page.wait_for_selector("#pii-modal.open", timeout=10_000)
            modal_txt = page.locator("#pii-modal").inner_text()
            assert "13800138000" not in modal_txt
            assert "phone" in modal_txt

            # 2. Click one-click SHA-256 redaction button -> modal closes & redacted pill appears
            page.click("#btn-confirm-redact")
            page.wait_for_function(
                "!document.getElementById('pii-modal').classList.contains('open')",
                timeout=10_000,
            )
            page.wait_for_function(
                "document.getElementById('table-pills').textContent.includes('SHA-256')",
                timeout=10_000,
            )

            # 3. Click 4-format export button -> renders 4 download links (HTML/PDF/PPTX/EXCEL)
            page.click("#btn-export-all")
            page.wait_for_function(
                "document.querySelectorAll('#export-links a.export-link').length === 4",
                timeout=30_000,
            )
            links_txt = page.locator("#export-links").inner_text().upper()
            for fmt in ("HTML", "PDF", "PPTX", "EXCEL"):
                assert fmt in links_txt
        finally:
            browser.close()
