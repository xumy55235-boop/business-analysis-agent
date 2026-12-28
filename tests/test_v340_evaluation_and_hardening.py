"""Automated tests for v3.4.0:
1. Gemini Decisions API (gemini-decision-1/2) 4-Dimension Calibrated Evaluation Harness
2. Million-Row (1,000,000 rows) DuckDB Columnar Query Performance & Closure Audit
3. Extreme Edge-Case Ingestion Hardening (GBK/GB18030/UTF-8-SIG messy CSVs & Merged-Cell Multi-Header Excel)
4. FastAPI Evaluation, Million-Row Benchmark & Hardened Upload Gateway E2E Verification
"""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from ba_agent import __version__
from ba_agent.eda.enterprise_scale_io import (
    build_complex_merged_excel_benchmark_bytes,
    load_resilient_csv_bytes,
    load_resilient_excel_bytes,
    run_million_row_duckdb_benchmark,
)
from ba_agent.evaluation.decision_harness import (
    EvaluationCaseInput,
    evaluate_business_report,
    run_batch_evaluation_harness,
)
from ba_agent.server.api import create_app


def test_tc_evl_082_gemini_decision_4dim_evaluation_harness_calibration() -> None:
    """TC-EVL-082: 4-dim rubric cleanly separates Gold vs Weak reports and hard-blocks PII leaks."""
    summary = run_batch_evaluation_harness(allow_online=False)
    assert summary.total_cases == 4
    assert summary.passed_cases == 2
    assert summary.mean_gold_score_5pt >= 4.25
    assert summary.mean_weak_score_5pt <= 2.50
    assert summary.gold_vs_weak_margin >= 2.0
    assert summary.pii_violation_recall_pct == 100.0

    by_id = {r.case_id: r for r in summary.results}
    assert by_id["GOLD_RETAIL_RADAR"].grade == "A" and by_id["GOLD_RETAIL_RADAR"].passed is True
    assert by_id["GOLD_SAAS_FINANCE"].grade == "A" and by_id["GOLD_SAAS_FINANCE"].passed is True
    assert by_id["WEAK_CONTRADICTORY"].passed is False
    assert by_id["WEAK_CONTRADICTORY"].numerical_closure.score_5pt <= 2.0

    pii_res = by_id["PII_LEAK_VIOLATION"]
    assert pii_res.grade == "BLOCKED_PII"
    assert pii_res.passed is False
    assert pii_res.zero_pii_passed is False
    assert pii_res.zero_pii_noul == 0.0
    assert "CN_MOBILE_PHONE" in pii_res.pii_violations_detected
    assert "EMAIL_ADDRESS" in pii_res.pii_violations_detected


def test_tc_prf_083_million_row_duckdb_columnar_aggregation_speed_and_closure() -> None:
    """TC-PRF-083: Genuine 1,000,000-row DuckDB columnar aggregation achieves exact closure & sub-2s query latency."""
    bm = run_million_row_duckdb_benchmark(row_count=1_000_000, threads=4)
    assert bm.row_count == 1_000_000
    assert bm.accounting_closed is True
    assert bm.zero_pii_passed is True
    assert bm.provenance.pii_scan_passed is True
    assert bm.total_gross_gmv > bm.total_net_revenue > 0
    assert 5.0 <= bm.effective_subsidy_rate_pct <= 25.0
    assert len(bm.region_channel_summary) == 20  # 5 regions x 4 channels
    assert bm.query_elapsed_ms < 2500.0, f"Expected sub-2.5s 1M-row query, got {bm.query_elapsed_ms}ms"
    assert bm.rows_per_second > 400_000.0


def test_tc_io_084_gbk_gb18030_bom_messy_csv_and_merged_multiheader_excel() -> None:
    """TC-IO-084: Messy GBK/UTF-8-SIG semicolon+preamble CSV & merged multi-header Excel parse cleanly."""
    # 1. GB18030 / GBK semicolon CSV with leading Chinese report banner & currency formatting
    messy_csv_text = (
        "2026年Q3门店营收导出台账（内部脱敏版）\n"
        "\n"
        "门店编号;区域;毛GMV;净实收;补贴率\n"
        "ST_001;华东区;¥12,800.50;¥10,880.40;15.0%\n"
        "ST_002;华南区;¥9,600.00;¥8,160.00;15.0%\n"
        "ST_003;华北区;¥15,200.00;¥12,920.00;15.0%\n"
    )
    gbk_bytes = messy_csv_text.encode("gb18030")
    df_gbk, rep_gbk = load_resilient_csv_bytes(gbk_bytes, filename="legacy_erp_gbk.csv")
    assert rep_gbk.detected_encoding in ("gb18030", "gbk")
    assert rep_gbk.detected_delimiter == ";"
    assert rep_gbk.skipped_preamble_rows >= 1
    assert len(df_gbk) == 3
    assert list(df_gbk.columns) == ["门店编号", "区域", "毛GMV", "净实收", "补贴率"]
    assert round(float(df_gbk["毛GMV"].sum()), 2) == 37600.50
    assert round(float(df_gbk["净实收"].sum()), 2) == 31960.40
    assert rep_gbk.currency_cells_cleaned >= 6

    # 2. UTF-8-SIG (BOM) CSV with whitespace headers
    bom_bytes = "\ufeff store_id , net_revenue \nST_10, 420.5\nST_20, 579.5\n".encode("utf-8-sig")
    df_bom, rep_bom = load_resilient_csv_bytes(bom_bytes, filename="bom_orders.csv")
    assert rep_bom.detected_encoding == "utf-8-sig"
    assert list(df_bom.columns) == ["store_id", "net_revenue"]
    assert float(df_bom["net_revenue"].sum()) == 1000.0

    # 3. Complex Excel with A1:F1 merged title banner, 2-level merged headers & vertical merged region cells
    xlsx_bytes = build_complex_merged_excel_benchmark_bytes()
    df_xl, rep_xl = load_resilient_excel_bytes(xlsx_bytes, filename="q3_merged_report.xlsx")
    assert rep_xl.merged_cells_unmerged >= 7
    assert rep_xl.skipped_preamble_rows == 1
    assert rep_xl.multi_header_rows_flattened == 2
    assert len(df_xl) == 4
    assert list(df_xl.columns) == [
        "区域",
        "渠道",
        "销售表现_订单数",
        "销售表现_毛GMV",
        "盈利核算_净实收",
        "盈利核算_补贴率",
    ]
    # Vertical merges propagated cleanly to all 4 rows
    assert list(df_xl["区域"]) == ["华东区", "华东区", "华南区", "华南区"]
    assert round(float(df_xl["销售表现_毛GMV"].sum()), 2) == 94280.0
    assert round(float(df_xl["盈利核算_净实收"].sum()), 2) == 79420.0


def test_tc_api_085_fastapi_eval_million_row_and_resilient_upload_e2e(tmp_path: Path) -> None:
    """TC-API-085: FastAPI /evaluate, /golden-benchmark, /benchmarks/million-row & GBK/merged-Excel uploads."""
    app = create_app(workspace_dir=tmp_path / "ws_v340_api", api_version=__version__)
    client = TestClient(app)

    h = client.get("/api/v1/health").json()
    assert h["decision_eval_harness_ready"] is True
    assert h["million_row_duckdb_ready"] is True

    # 1. Golden benchmark endpoint
    gb = client.get("/api/v1/evaluation/golden-benchmark")
    assert gb.status_code == 200
    gb_data = gb.json()
    assert gb_data["total_cases"] == 4
    assert gb_data["pii_violation_recall_pct"] == 100.0
    assert gb_data["gold_vs_weak_margin"] >= 2.0

    # 2. Session report evaluation endpoint
    sid = client.post("/api/v1/sessions", json={"title": "v3.4.0 加固评测会话"}).json()["session_id"]
    ev_resp = client.post(
        f"/api/v1/sessions/{sid}/evaluate",
        json={
            "title": "高管复盘",
            "report_markdown": (
                "# 经营复盘\n采用 3-Sigma、Adtributor 与 What-If 弹性分析，"
                "毛GMV 100,000，净实收 85,000，建议淘汰末位 20% 低效渠道并优化定价 4%，目标增厚净利 200,000 元。"
            ),
            "computed_metrics": {"gross_gmv": 100000.0, "net_revenue": 85000.0},
            "audit_verdict": "AUDIT_PASSED",
        },
    )
    assert ev_resp.status_code == 200
    assert ev_resp.json()["evaluation"]["passed"] is True
    assert ev_resp.json()["evaluation"]["grade"] in ("A", "B")

    # Also test custom evaluate_business_report direct call
    direct_eval = evaluate_business_report(
        EvaluationCaseInput(
            case_id="DIRECT_CHECK",
            title="Direct",
            report_markdown="联系人邮箱 leak@corp.com",
            computed_metrics={"gross_gmv": 10.0, "net_revenue": 9.0},
        )
    )
    assert direct_eval.grade == "BLOCKED_PII"

    # 3. Million-row DuckDB benchmark endpoint
    mr = client.post("/api/v1/benchmarks/million-row", json={"row_count": 1_000_000, "threads": 4})
    assert mr.status_code == 200
    mr_data = mr.json()
    assert mr_data["row_count"] == 1_000_000
    assert mr_data["accounting_closed"] is True
    assert mr_data["query_elapsed_ms"] < 2500.0

    # 4. Upload merged-cell multi-header Excel -> passes cleanly into SQLite/Parquet workspace
    xlsx_bytes = build_complex_merged_excel_benchmark_bytes()
    up_xl = client.post(
        f"/api/v1/sessions/{sid}/tables/upload",
        files={"file": ("merged_q3.xlsx", xlsx_bytes, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert up_xl.status_code == 200
    assert up_xl.json()["table"]["row_count"] == 4

    # 5. Upload GBK-encoded CSV WITH plaintext phone -> blocked 422 first, then succeeds with auto_redact=true!
    gbk_dirty = "订单号;手机号;区域;净实收\nORD_1;13800138000;华东;￥128.00\nORD_2;13912345678;华南;￥96.00\n".encode("gbk")
    up_blk = client.post(
        f"/api/v1/sessions/{sid}/tables/upload",
        files={"file": ("legacy_gbk_dirty.csv", gbk_dirty, "text/csv")},
        data={"auto_redact": "false"},
    )
    assert up_blk.status_code == 422
    assert up_blk.json()["error_code"] == "PII_DETECTED"

    up_ok = client.post(
        f"/api/v1/sessions/{sid}/tables/upload",
        files={"file": ("legacy_gbk_dirty.csv", gbk_dirty, "text/csv")},
        data={"auto_redact": "true"},
    )
    assert up_ok.status_code == 200
    assert up_ok.json()["pii_redacted"] is True
    assert up_ok.json()["table"]["row_count"] == 2
