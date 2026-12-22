"""Automated tests for v2.3.0: Morphology A Visual What-If Sliders & Executive Pinboard."""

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


def _find_free_port_v230() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@contextmanager
def _run_live_uvicorn_v230(workspace_dir: Path) -> Iterator[str]:
    port = _find_free_port_v230()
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


def test_tc_uix_065_wacc_valuation_coupling_and_pinboard_crud(tmp_path: Path) -> None:
    """TC-UIX-065: Verify WACC slider couples to DCF NPV and Pinboard add/delete persists in SQLite."""
    ws_dir = tmp_path / "ws_uix_api"
    app = create_app(workspace_dir=ws_dir, api_version=__version__)
    client = TestClient(app)
    sid = client.post("/api/v1/sessions", json={"title": "WACC 与大屏测试"}).json()["session_id"]

    low_wacc = client.post(
        f"/api/v1/sessions/{sid}/what-if",
        json={"asp_delta_pct": 5.0, "drop_bottom_n_pct_groups": 20.0, "wacc_pct": 8.0},
    ).json()
    high_wacc = client.post(
        f"/api/v1/sessions/{sid}/what-if",
        json={"asp_delta_pct": 5.0, "drop_bottom_n_pct_groups": 20.0, "wacc_pct": 14.0},
    ).json()

    assert low_wacc["dcf_valuation"]["wacc_pct"] == 8.0
    assert high_wacc["dcf_valuation"]["wacc_pct"] == 14.0
    assert low_wacc["dcf_valuation"]["npv"] > high_wacc["dcf_valuation"]["npv"]

    # Pin two charts via add endpoint
    wf_ch = low_wacc["waterfall_chart"]
    tor_ch = low_wacc["tornado_chart"]
    r1 = client.post(f"/api/v1/sessions/{sid}/pinned-charts/add", json=wf_ch)
    r2 = client.post(f"/api/v1/sessions/{sid}/pinned-charts/add", json=tor_ch)
    assert r1.status_code == 200 and r2.status_code == 200
    assert len(r2.json()["pinned_charts"]) == 2

    # Unpin one chart and verify persistence across fresh app instance
    r_del = client.delete(f"/api/v1/sessions/{sid}/pinned-charts/{wf_ch['chart_id']}")
    assert r_del.status_code == 200 and len(r_del.json()["pinned_charts"]) == 1

    client2 = TestClient(create_app(workspace_dir=ws_dir, api_version=__version__))
    reloaded = client2.get(f"/api/v1/sessions/{sid}").json()
    assert len(reloaded["pinned_charts"]) == 1
    assert reloaded["pinned_charts"][0]["chart_id"] == tor_ch["chart_id"]


def test_tc_uix_066_playwright_e2e_whatif_sliders_live_recalc(tmp_path: Path) -> None:
    """TC-UIX-066: Playwright E2E test of 7 What-If sliders live-updating KPIs, DCF NPV & 2 Plotly charts."""
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and DEFAULT_PLAYWRIGHT_BROWSERS_DIR.exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(DEFAULT_PLAYWRIGHT_BROWSERS_DIR)

    from playwright.sync_api import sync_playwright

    with _run_live_uvicorn_v230(tmp_path / "ws_e2e_sliders") as base_url, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(base_url, wait_until="load")
            page.wait_for_selector(".demo-item", timeout=10_000)

            # Switch to What-If Sliders tab -> auto-runs initial simulation
            page.click('.tab-btn[data-tab="whatif"]')
            page.wait_for_selector("#whatif-waterfall-plot svg.main-svg", timeout=15_000)
            page.wait_for_selector("#whatif-tornado-plot svg.main-svg", timeout=15_000)

            before_strip = page.locator("#whatif-kpi-strip").inner_text()
            assert "DCF" in before_strip and "PASS" in before_strip

            # Adjust ASP to +10%, fixed cost to -20%, WACC to 8.0% and trigger live recalc
            page.locator("#slider-asp").fill("10")
            page.locator("#slider-fixed").fill("-20")
            page.locator("#slider-wacc").fill("8")
            page.click("#btn-run-whatif")

            page.wait_for_function(
                "document.getElementById('whatif-kpi-strip').textContent.includes('WACC=8%')",
                timeout=10_000,
            )
            after_strip = page.locator("#whatif-kpi-strip").inner_text()
            assert after_strip != before_strip
            assert page.locator("#val-asp").inner_text() == "+10%"
            assert page.locator("#val-wacc").inner_text() == "8.0%"
        finally:
            browser.close()


def test_tc_uix_067_playwright_e2e_pinboard_assembly_and_reload_persistence(tmp_path: Path) -> None:
    """TC-UIX-067: Playwright E2E pin charts to Executive Dashboard, reload page, verify & unpin."""
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and DEFAULT_PLAYWRIGHT_BROWSERS_DIR.exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(DEFAULT_PLAYWRIGHT_BROWSERS_DIR)

    from playwright.sync_api import sync_playwright

    with _run_live_uvicorn_v230(tmp_path / "ws_e2e_pinboard") as base_url, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(base_url, wait_until="load")
            page.wait_for_selector(".demo-item", timeout=10_000)

            # 1. Open What-If tab and pin BOTH Waterfall & Tornado charts to Pinboard
            page.click('.tab-btn[data-tab="whatif"]')
            page.wait_for_selector("#whatif-waterfall-plot svg.main-svg", timeout=15_000)
            page.click("#btn-pin-whatif-wf")
            page.wait_for_function("document.getElementById('pin-count').textContent === '1'", timeout=10_000)
            page.click("#btn-pin-whatif-tor")
            page.wait_for_function("document.getElementById('pin-count').textContent === '2'", timeout=10_000)

            # 2. Reload entire browser page -> verify SQLite rehydrates both pinned charts
            page.reload(wait_until="load")
            page.wait_for_function("document.getElementById('pin-count').textContent === '2'", timeout=10_000)
            page.click('.tab-btn[data-tab="pinboard"]')
            page.wait_for_function(
                "document.querySelectorAll('#pinboard-grid .pinned-card svg.main-svg').length >= 2",
                timeout=15_000,
            )

            # 3. Unpin one card -> count drops to 1
            page.locator("#pinboard-grid .btn-unpin").first.click()
            page.wait_for_function("document.getElementById('pin-count').textContent === '1'", timeout=10_000)
            assert page.locator("#pinboard-grid .pinned-card").count() == 1
        finally:
            browser.close()
