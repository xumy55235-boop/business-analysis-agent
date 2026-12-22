"""Automated tests for v2.0.0: FastAPI SSE/WebSocket Streaming Server & PII Redaction Gateway."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from ba_agent import __version__
from ba_agent.compliance.privacy_guard import SHA256_HEX_RE
from ba_agent.server.api import create_app


def _parse_sse_frames(raw_text: str) -> list[dict]:
    frames: list[dict] = []
    for block in raw_text.strip().split("\n\n"):
        data_lines = [line[6:] for line in block.splitlines() if line.startswith("data: ")]
        if data_lines:
            frames.append(json.loads("\n".join(data_lines)))
    return frames


def test_tc_api_057_health_dictionary_demos_and_sqlite_persistence(tmp_path: Path) -> None:
    """TC-API-057: Health, semantic dictionary, demo catalog & SQLite session survival across restarts."""
    ws_dir = tmp_path / "workspace"
    app1 = create_app(workspace_dir=ws_dir, api_version=__version__)
    client1 = TestClient(app1)

    h = client1.get("/api/v1/health")
    assert h.status_code == 200
    h_json = h.json()
    assert h_json["status"] == "ok" and h_json["version"] == __version__
    assert h_json["zero_pii_redline"] is True
    assert len(h_json["supported_chart_types"]) == 10
    assert h_json["semantic_metric_count"] >= 14

    demos = client1.get("/api/v1/demos").json()["demos"]
    assert len(demos) >= 8

    mdict = client1.get("/api/v1/metrics/dictionary").json()
    assert mdict["count"] >= 14
    assert any(m["metric_id"] == "net_roas" for m in mdict["metrics"])

    created = client1.post(
        "/api/v1/sessions",
        json={"title": "瑞幸华东门店巡检会话", "industry_domain": "chain_retail_fb"},
    ).json()
    sid = created["session_id"]
    pin_resp = client1.put(
        f"/api/v1/sessions/{sid}/pinned-charts",
        json={"pinned_charts": [{"chart_id": "c1", "title": "门店竞争散点图"}]},
    )
    assert pin_resp.status_code == 200

    # Re-instantiate a completely fresh FastAPI app against the same SQLite directory
    app2 = create_app(workspace_dir=ws_dir, api_version=__version__)
    client2 = TestClient(app2)
    fetched = client2.get(f"/api/v1/sessions/{sid}")
    assert fetched.status_code == 200
    body = fetched.json()
    assert body["title"] == "瑞幸华东门店巡检会话"
    assert len(body["pinned_charts"]) == 1


def test_tc_api_058_upload_pii_block_and_one_click_sha256_redaction(tmp_path: Path) -> None:
    """TC-API-058: Block raw PII CSV upload with 422 preview, then succeed via one-click SHA-256 redaction."""
    app = create_app(workspace_dir=tmp_path / "ws_pii", api_version=__version__)
    client = TestClient(app)
    sid = client.post("/api/v1/sessions", json={"title": "隐私网关测试"}).json()["session_id"]

    dirty_csv = (
        b"order_id,phone,email,net_amount\n"
        b"ORD001,13800138000,alice@example.com,32.5\n"
        b"ORD002,13912345678,bob@example.com,48.0\n"
    )

    # 1. Standalone preview mode detects PII and never echoes raw phone/email
    prev_res = client.post(
        "/api/v1/privacy/preview-redact",
        files={"file": ("raw_orders.csv", dirty_csv, "text/csv")},
        data={"apply_redaction": "false"},
    )
    assert prev_res.status_code == 200
    prev_data = prev_res.json()["preview"]
    assert prev_data["has_pii"] is True
    assert len(prev_data["findings"]) >= 2
    assert "13800138000" not in prev_res.text

    # 2. Uploading without auto_redact is rejected with HTTP 422
    blocked = client.post(
        f"/api/v1/sessions/{sid}/tables/upload",
        files={"file": ("raw_orders.csv", dirty_csv, "text/csv")},
        data={"auto_redact": "false"},
    )
    assert blocked.status_code == 422
    assert blocked.json()["error_code"] == "PII_DETECTED"
    assert len(client.get(f"/api/v1/sessions/{sid}").json()["tables"]) == 0

    # 3. Re-uploading with auto_redact=true hashes PII locally and passes Zero-PII gate
    accepted = client.post(
        f"/api/v1/sessions/{sid}/tables/upload",
        files={"file": ("raw_orders.csv", dirty_csv, "text/csv")},
        data={"auto_redact": "true"},
    )
    assert accepted.status_code == 200
    acc_body = accepted.json()
    assert acc_body["uploaded"] is True and acc_body["pii_redacted"] is True

    # Confirm persisted parquet has 64-char SHA-256 digests and zero plaintext PII
    loaded_dfs = app.state.store.load_session_dataframes(sid)
    assert len(loaded_dfs) == 1
    _, saved_df, _ = loaded_dfs[0]
    assert all(SHA256_HEX_RE.match(str(v)) for v in saved_df["phone"])
    assert all(SHA256_HEX_RE.match(str(v)) for v in saved_df["email"])


def test_tc_api_059_sse_streaming_analysis_protocol(tmp_path: Path) -> None:
    """TC-API-059: Verify SSE streams ordered plan/hygiene/code/stdout/audit/chart/report/done frames."""
    app = create_app(workspace_dir=tmp_path / "ws_sse", api_version=__version__)
    client = TestClient(app)
    sid = client.post("/api/v1/sessions", json={"title": "SSE 异常巡检流"}).json()["session_id"]

    load_r = client.post(f"/api/v1/sessions/{sid}/load-demo", json={"demo_id": "store_anomaly_radar"})
    assert load_r.status_code == 200 and load_r.json()["table"]["row_count"] == 180

    sse_res = client.post(
        f"/api/v1/sessions/{sid}/analyze/stream",
        json={"question": "使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图Plotly可视化图表"},
    )
    assert sse_res.status_code == 200
    assert "text/event-stream" in sse_res.headers["content-type"]

    frames = _parse_sse_frames(sse_res.text)
    events = [f["event"] for f in frames]
    for required_ev in ("plan", "hygiene", "code", "stdout", "audit", "chart", "report", "done"):
        assert required_ev in events, f"Missing SSE event '{required_ev}' in {events}"

    audit_frame = next(f for f in frames if f["event"] == "audit")
    assert audit_frame["data"]["verdict"] == "AUDIT_PASSED"
    chart_frame = next(f for f in frames if f["event"] == "chart")
    assert "data" in json.loads(chart_frame["data"]["figure_json"])

    # Verify turn persisted in SQLite
    sess = client.get(f"/api/v1/sessions/{sid}").json()
    assert len(sess["messages"]) == 2
    assert sess["messages"][-1]["audit_verdict"] == "AUDIT_PASSED"


def test_tc_api_060_websocket_streaming_and_what_if_endpoint(tmp_path: Path) -> None:
    """TC-API-060: Verify WebSocket real-time streaming protocol & interactive What-If API."""
    app = create_app(workspace_dir=tmp_path / "ws_socket", api_version=__version__)
    client = TestClient(app)
    sid = client.post("/api/v1/sessions", json={"title": "WebSocket + What-If 会话"}).json()["session_id"]
    client.post(f"/api/v1/sessions/{sid}/load-demo", json={"demo_id": "what_if_pnl"})

    received: list[dict] = []
    with client.websocket_connect(f"/api/v1/ws/sessions/{sid}") as ws:
        ws.send_json({"action": "ping"})
        pong = ws.receive_json()
        assert pong["event"] == "pong"

        ws.send_json(
            {
                "action": "analyze",
                "question": "做一次What-If反事实沙盘模拟：如果砍掉末位 20% 低效渠道并将客单价上调 4%，假设价格弹性为 -0.5",
            }
        )
        while True:
            frame = ws.receive_json()
            received.append(frame)
            if frame["event"] in ("done", "error"):
                break

    ev_names = [f["event"] for f in received]
    assert "plan" in ev_names and "audit" in ev_names and "chart" in ev_names and "done" in ev_names
    assert received[-1]["data"]["audit_verdict"] == "AUDIT_PASSED"

    # Interactive slider What-If endpoint
    wi_res = client.post(
        f"/api/v1/sessions/{sid}/what-if",
        json={
            "drop_bottom_n_pct_groups": 20.0,
            "asp_delta_pct": 4.0,
            "price_elasticity": -0.5,
            "fixed_cost_delta_pct": -10.0,
        },
    )
    assert wi_res.status_code == 200
    wi_data = wi_res.json()
    assert wi_data["profit_bridge_closure_ok"] is True
    assert wi_data["deltas"]["net_profit"] > 0
    assert "data" in json.loads(wi_data["waterfall_chart"]["figure_json"])
    assert "data" in json.loads(wi_data["tornado_chart"]["figure_json"])


def test_tc_api_061_four_format_export_and_download_api(tmp_path: Path) -> None:
    """TC-API-061: Trigger 4-format export via API and download valid HTML, PDF, PPTX & Excel files."""
    app = create_app(workspace_dir=tmp_path / "ws_export", api_version=__version__)
    client = TestClient(app)
    sid = client.post("/api/v1/sessions", json={"title": "四格式交付下载测试"}).json()["session_id"]
    client.post(f"/api/v1/sessions/{sid}/load-demo", json={"demo_id": "store_anomaly_radar"})

    exp_res = client.post(
        f"/api/v1/sessions/{sid}/exports",
        json={"include_pdf": True, "offline_plotlyjs": False},
    )
    assert exp_res.status_code == 200
    exp_body = exp_res.json()
    assert exp_body["export_count"] == 4
    by_fmt = {e["format_name"]: e for e in exp_body["exports"]}
    assert set(by_fmt.keys()) == {"html", "pdf", "pptx", "excel"}

    for fmt, meta in by_fmt.items():
        dl = client.get(meta["download_url"])
        assert dl.status_code == 200
        assert len(dl.content) == meta["size_bytes"]
        assert dl.headers.get("x-content-sha256") == meta["sha256"]
        if fmt == "pdf":
            assert dl.content.startswith(b"%PDF-")
        elif fmt in ("pptx", "excel"):
            assert dl.content.startswith(b"PK")  # OOXML zip magic bytes
        elif fmt == "html":
            assert b"<!DOCTYPE html>" in dl.content
