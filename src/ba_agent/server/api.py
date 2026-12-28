"""FastAPI Async SSE & WebSocket Streaming Backend Core (v2.0.0 — Gen-2 Milestone).

Shared backend engine serving BOTH:
- Morphology A: Three-pane Web workbench + PyWebView Windows Desktop App (`v2.2.0` ~ `v2.4.0`)
- Morphology B: Cross-platform Flutter 3.50 Windows + Android `.apk` App (`v2.6.0` ~ `v3.0.0`)

Capabilities:
- SQLite + Parquet workspace & multi-turn session persistence
- Multi-format file upload + Local One-Click SHA-256 PII Redaction Preview/Transform Gateway
- Real-time SSE (`POST /api/v1/sessions/{id}/analyze/stream`) & WebSocket (`WS /api/v1/ws/sessions/{id}`)
  streaming frames: `plan`, `hygiene`, `code`, `stdout`, `audit`, `chart`, `report`, `done`
- Interactive What-If slider & NL simulation endpoint + 4-format deliverable export & download API
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import socket
import time
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.anomaly_radar import generate_store_anomaly_radar_benchmark
from ba_agent.analytics.causal_inference import generate_causal_ab_and_did_benchmarks
from ba_agent.analytics.customer_lifecycle import generate_customer_lifecycle_benchmark
from ba_agent.analytics.finance_risk_rootcause import generate_root_cause_anomaly_benchmark
from ba_agent.analytics.forecasting_ml import generate_forecasting_and_churn_benchmarks
from ba_agent.analytics.what_if_simulator import (
    StatefulWhatIfSession,
    WhatIfLeverSpec,
    generate_channel_pnl_benchmark,
    parse_what_if_instruction,
)
from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    PIIComplianceError,
    build_provenance_record,
)
from ba_agent.compliance.redaction_gateway import (
    apply_one_click_sha256_redaction,
    load_tabular_bytes,
    preview_dataframe_pii_redaction,
)
from ba_agent.config import AgentSettings
from ba_agent.domain.multi_industry import compute_dcf_valuation
from ba_agent.eda.data_hygiene import generate_dirty_omniretail_benchmark
from ba_agent.eda.enterprise_scale_io import run_million_row_duckdb_benchmark
from ba_agent.evaluation.decision_harness import (
    EvaluationCaseInput,
    evaluate_business_report,
    run_batch_evaluation_harness,
)
from ba_agent.export.deliverables import (
    ExportBundleRequest,
    export_all_four_deliverables,
)
from ba_agent.intel.market_rag import generate_market_intel_benchmarks
from ba_agent.multimodal.vision_voice import (
    extract_table_from_filing_image,
    generate_synthetic_filing_chart_image,
    synthesize_executive_voice_briefing,
    transcribe_voice_bi_query,
)
from ba_agent.prompts.loader import PromptRegistry
from ba_agent.semantic.metric_layer import SemanticMetricLayer
from ba_agent.server.session_store import WorkspaceSessionStore
from ba_agent.ui.web_workbench import render_workbench_html
from ba_agent.viz.plotly_engine import (
    SUPPORTED_CHART_TYPES,
    ChartArtifact,
    auto_generate_executive_charts,
    build_sensitivity_tornado_chart,
    build_waterfall_attribution_chart,
)


class CreateSessionPayload(BaseModel):
    title: str = "新建商业分析会话"
    industry_domain: str = "cross_industry"


class LoadDemoPayload(BaseModel):
    demo_id: str = "store_anomaly_radar"


class AnalyzeRequestPayload(BaseModel):
    question: str = Field(..., min_length=2)
    demo_id: str | None = None


class WhatIfRequestPayload(BaseModel):
    instruction: str = ""
    asp_delta_pct: float = 0.0
    volume_delta_pct: float = 0.0
    price_elasticity: float | None = None
    drop_bottom_n_pct_groups: float = 0.0
    drop_group_col: str | None = None
    cogs_delta_pct: float = 0.0
    marketing_spend_delta_pct: float = 0.0
    fixed_cost_delta_pct: float = 0.0
    return_rate_delta_pct_pts: float = 0.0
    subsidy_rate_delta_pct_pts: float = 0.0
    wacc_pct: float = 10.0


class PinChartItemPayload(BaseModel):
    chart_id: str
    chart_type: str = "custom"
    title: str
    figure_json: str
    insights: list[str] = Field(default_factory=list)


class ExportRequestPayload(BaseModel):
    title: str | None = None
    include_pdf: bool = True
    offline_plotlyjs: bool = True


class PinChartsPayload(BaseModel):
    pinned_charts: list[dict[str, Any]]


class VoiceBriefingRequestPayload(BaseModel):
    title: str | None = None
    custom_script: str | None = None
    voice: str = "Kore"
    style: str = "calm, authoritative, executive briefing tone"
    allow_online: bool = False


class EvaluateReportPayload(BaseModel):
    title: str | None = None
    report_markdown: str | None = None
    computed_metrics: dict[str, Any] | None = None
    audit_verdict: str | None = None
    allow_online: bool = False


class MillionRowBenchmarkPayload(BaseModel):
    row_count: int = Field(default=1_000_000, ge=10_000, le=5_000_000)
    threads: int = Field(default=4, ge=1, le=16)


DEMO_CATALOG: list[dict[str, str]] = [
    {
        "demo_id": "store_anomaly_radar",
        "title": "连锁门店异常巡检雷达与竞争散点图 (180店)",
        "industry_domain": "visual_anomaly_radar",
        "default_question": "使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图Plotly可视化图表",
    },
    {
        "demo_id": "what_if_pnl",
        "title": "全渠道经营损益与 What-If 反事实推演 (10渠道×12月)",
        "industry_domain": "what_if_semantic_simulation",
        "default_question": "做一次What-If反事实沙盘模拟：如果砍掉末位 20% 低效渠道并将客单价上调 4%，假设价格弹性为 -0.5，按企业指标口径净利变化多少？",
    },
    {
        "demo_id": "chain_retail_dirty",
        "title": "全渠道零售脏订单自动清洗与渠道拆解 (1,200单)",
        "industry_domain": "chain_retail_fb",
        "default_question": "清洗并拆解2026年Q3全渠道门店订单的区域与渠道净实收贡献及折扣补贴率",
    },
    {
        "demo_id": "customer_lifecycle",
        "title": "会员 Cohort 留存、LTV 与 RFM 分群诊断",
        "industry_domain": "customer_lifecycle_growth",
        "default_question": "对6个月会员流水做Cohort留存、12个月LTV预测、RFM分群与帕累托基尼集中度诊断",
    },
    {
        "demo_id": "causal_did",
        "title": "门店加密开店分流 DID 双重差分因果评估",
        "industry_domain": "causal_ab_experiment_did",
        "default_question": "采用双重差分(DID)评估新开加密门店对周边老店日杯量的真实分流影响",
    },
    {
        "demo_id": "forecasting_shap",
        "title": "时间序列杯量预测与 LightGBM + TreeSHAP 归因",
        "industry_domain": "forecasting_ml_shap",
        "default_question": "基于历史日杯量做未来14天SARIMAX杯量预测与LightGBM+SHAP天气促销归因",
    },
    {
        "demo_id": "rootcause_adtributor",
        "title": "Adtributor 多维营收异动根因自动下钻",
        "industry_domain": "finance_risk_rootcause",
        "default_question": "用Adtributor对全渠道营收异动切片做多维根因下钻，定位核心罪魁祸首组合",
    },
    {
        "demo_id": "market_rag",
        "title": "行业竞品公开财报对标与 Hybrid RAG 研报溯源",
        "industry_domain": "market_intel_rag",
        "default_question": "对比现制咖啡行业竞品公开财报ROE与门店盈利水平，测算TAM/SAM/SOM市场空间并从研报知识库检索下沉市场证据",
    },
]


def _api_load_demo_dataset(demo_id: str) -> tuple[str, pd.DataFrame, DataProvenanceRecord]:
    if demo_id == "store_anomaly_radar":
        df, prov, _ = generate_store_anomaly_radar_benchmark(seed=42)
        return "store_kpi_radar", df, prov
    if demo_id == "what_if_pnl":
        df, prov = generate_channel_pnl_benchmark(seed=42)
        return "channel_pnl", df, prov
    if demo_id == "chain_retail_dirty":
        df, prov, _ = generate_dirty_omniretail_benchmark(seed=42)
        return "orders_q3", df, prov
    if demo_id == "customer_lifecycle":
        df, prov = generate_customer_lifecycle_benchmark(seed=42)
        return "member_orders", df, prov
    if demo_id == "causal_did":
        datasets, provs = generate_causal_ab_and_did_benchmarks(seed=42)
        return "store_did_panel", datasets["SYNTH_STORE_DID_PANEL_V4"], provs[1]
    if demo_id == "forecasting_shap":
        datasets, provs = generate_forecasting_and_churn_benchmarks(seed=42)
        return "daily_demand", datasets["SYNTH_DAILY_DEMAND_V5"], provs[0]
    if demo_id == "rootcause_adtributor":
        df, prov = generate_root_cause_anomaly_benchmark(seed=42)
        return "anomaly_cube", df, prov
    if demo_id == "market_rag":
        df, prov, _ = generate_market_intel_benchmarks()
        return "peer_filings", df, prov
    raise KeyError(f"Unknown demo_id: {demo_id}")


def _api_sanitize_table_name(filename: str) -> str:
    stem = Path(filename).stem
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", stem).strip("_").lower()
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"tbl_{cleaned or 'data'}"
    return cleaned[:48]


def _api_make_frame(event: str, seq: int, data: dict[str, Any]) -> dict[str, Any]:
    return {
        "event": event,
        "seq": seq,
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        "data": data,
    }


def _api_run_analysis_frames(
    store: WorkspaceSessionStore,
    agent: CodeActBusinessAgent,
    session_id: str,
    *,
    question: str,
    demo_id: str | None = None,
) -> Iterator[dict[str, Any]]:
    """Run Code-Act analysis + auto Plotly charts, yielding structured real-time stream frames."""
    t0 = time.perf_counter()
    seq = 0
    all_frames: list[dict[str, Any]] = []

    def emit(event: str, data: dict[str, Any]) -> dict[str, Any]:
        nonlocal seq
        seq += 1
        frame = _api_make_frame(event, seq, data)
        all_frames.append(frame)
        return frame

    # Ensure at least one table is present (auto-load requested or default demo if empty)
    loaded = store.load_session_dataframes(session_id)
    if not loaded:
        chosen_demo = demo_id or "store_anomaly_radar"
        t_name, df_demo, prov_demo = _api_load_demo_dataset(chosen_demo)
        store.save_session_table(session_id, table_name=t_name, df=df_demo, provenance=prov_demo)
        loaded = store.load_session_dataframes(session_id)

    store.append_message(session_id, role="user", content=question)

    table_specs: list[TableInputSpec] = []
    for t_name, df, prov_dict in loaded:
        table_specs.append(
            TableInputSpec(
                table_name=t_name,
                source=df,
                industry_domain=str(prov_dict.get("industry_domain", "cross_industry")),
                source_category=str(prov_dict.get("source_category", "Class-A")),
                source_description=str(prov_dict.get("source_description", t_name)),
                time_span=str(prov_dict.get("time_span", "N/A")),
                acquisition_method=str(prov_dict.get("acquisition_method", "workspace_upload")),
            )
        )

    result = agent.analyze(question=question, tables=table_specs)

    yield emit(
        "plan",
        {
            "industry_domain": result.plan.industry_domain,
            "target_tables": list(result.plan.target_tables),
            "hypotheses": list(result.plan.hypotheses),
            "version": result.version,
        },
    )

    for tbl_name, hyg in result.hygiene_reports.items():
        yield emit(
            "hygiene",
            {
                "table_name": tbl_name,
                "raw_rows": hyg.raw_rows,
                "clean_rows": hyg.clean_rows,
                "duplicate_pk_removed": hyg.duplicate_pk_removed,
                "null_critical_removed": hyg.null_critical_removed,
                "negative_anomalies_removed": hyg.negative_anomalies_removed,
            },
        )

    for att in result.code_attempts:
        yield emit(
            "code",
            {
                "attempt": att.attempt,
                "code": att.code,
                "success": att.success,
                "error_type": att.error_type,
                "used_self_healing": result.used_self_healing and att.attempt > 1,
            },
        )
        yield emit(
            "stdout",
            {
                "attempt": att.attempt,
                "stdout": att.stdout,
                "elapsed_ms": att.elapsed_ms,
                "metrics": result.computed_metrics if att.success else {},
            },
        )

    yield emit(
        "audit",
        {
            "verdict": result.audit_report.verdict,
            "zero_pii_passed": result.audit_report.zero_pii_passed,
            "accounting_closed": result.audit_report.accounting_closed,
            "metrics_verified": result.audit_report.metrics_verified,
            "checks_passed": list(result.audit_report.checks_passed),
            "issues": list(result.audit_report.issues),
        },
    )

    # Auto-generate executive Plotly charts from the primary loaded DataFrame
    primary_name, primary_df, _ = loaded[0]
    charts: list[ChartArtifact] = auto_generate_executive_charts(
        primary_df,
        question=question,
        dataset_id=primary_name,
    )
    serialized_charts: list[dict[str, Any]] = []
    for ch in charts:
        chart_payload = {
            "chart_id": ch.chart_id,
            "chart_type": ch.chart_type,
            "title": ch.title,
            "subtitle": ch.subtitle,
            "industry_domain": ch.industry_domain,
            "trace_count": ch.trace_count,
            "figure_json": ch.figure_json,
            "insights": list(ch.insights),
        }
        serialized_charts.append(chart_payload)
        yield emit("chart", chart_payload)

    yield emit(
        "report",
        {
            "markdown": result.executive_report_markdown,
            "computed_metrics": result.computed_metrics,
        },
    )

    saved_msg = store.append_message(
        session_id,
        role="assistant",
        content=result.executive_report_markdown,
        metrics=result.computed_metrics,
        charts=serialized_charts,
        events=[{"event": f["event"], "seq": f["seq"]} for f in all_frames],
        audit_verdict=result.audit_report.verdict,
    )
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    yield emit(
        "done",
        {
            "session_id": session_id,
            "message_id": saved_msg["message_id"],
            "audit_verdict": result.audit_report.verdict,
            "chart_count": len(serialized_charts),
            "elapsed_ms": elapsed_ms,
        },
    )


_API_PLOTLY_JS_CACHE: str | None = None


def _api_get_plotly_js() -> str:
    global _API_PLOTLY_JS_CACHE
    if _API_PLOTLY_JS_CACHE is None:
        from plotly.offline import get_plotlyjs

        _API_PLOTLY_JS_CACHE = str(get_plotlyjs())
    return _API_PLOTLY_JS_CACHE


def _api_compute_sync_fingerprint(sess: dict[str, Any]) -> str:
    """Compute a deterministic SHA-256 state fingerprint for Morphology A <-> B sync checks."""
    canonical = {
        "session_id": sess["session_id"],
        "title": sess["title"],
        "updated_at": sess["updated_at"],
        "table_ids": [t["table_id"] for t in sess.get("tables", [])],
        "message_ids": [m["message_id"] for m in sess.get("messages", [])],
        "pinned_chart_ids": [str(c.get("chart_id", "")) for c in sess.get("pinned_charts", [])],
        "export_ids": [e["export_id"] for e in sess.get("exports", [])],
    }
    raw = json.dumps(canonical, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _api_detect_lan_ipv4_addresses() -> list[str]:
    """Return local loopback + LAN IPv4 addresses so Android/Flutter clients can connect over Wi-Fi."""
    ips: list[str] = ["127.0.0.1"]
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = str(info[4][0])
            if ip and ip not in ips and not ip.startswith("169.254."):
                ips.append(ip)
    except OSError:
        pass
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            primary_ip = str(s.getsockname()[0])
            if primary_ip and primary_ip not in ips:
                ips.append(primary_ip)
    except OSError:
        pass
    return ips


def create_app(
    workspace_dir: str | Path | None = None,
    *,
    api_version: str = "3.4.0",
) -> FastAPI:
    """Create the FastAPI async streaming application shared by Morphology A & B."""
    ws_path = Path(workspace_dir) if workspace_dir else Path("./.ba_agent_workspace")
    store = WorkspaceSessionStore(ws_path)
    settings = AgentSettings()
    registry = PromptRegistry()
    agent = CodeActBusinessAgent(settings=settings, prompt_registry=registry)
    semantic_layer = SemanticMetricLayer()

    app = FastAPI(
        title="Business Analysis Agent Unified API",
        version=api_version,
        description="Gemini 4 Code-Act Async SSE/WebSocket Backend for Morphology A & B Apps",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.store = store
    app.state.agent = agent
    app.state.semantic_layer = semantic_layer

    @app.get("/", response_class=HTMLResponse)
    @app.get("/workbench", response_class=HTMLResponse)
    def workbench_ui() -> HTMLResponse:
        return HTMLResponse(content=render_workbench_html(api_version=api_version))

    @app.get("/api/v1/assets/plotly.min.js")
    def serve_offline_plotly_js() -> Response:
        return Response(
            content=_api_get_plotly_js(),
            media_type="application/javascript; charset=utf-8",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    @app.get("/api/v1/config/models")
    def get_model_config() -> dict[str, Any]:
        return {
            "planner_model": settings.gemini_planner_model,
            "coder_model": settings.gemini_coder_model,
            "fast_model": settings.gemini_fast_model,
            "vision_model": settings.gemini_vision_model,
            "transcribe_model": settings.gemini_transcribe_model,
            "tts_model": settings.gemini_tts_model,
            "gemini_api_key_configured": bool(settings.gemini_api_key),
            "tavily_api_key_configured": bool(settings.tavily_api_key),
        }

    @app.get("/api/v1/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": api_version,
            "zero_pii_redline": True,
            "multimodal_vision_ready": True,
            "voice_bi_ready": True,
            "decision_eval_harness_ready": True,
            "million_row_duckdb_ready": True,
            "supported_chart_types": list(SUPPORTED_CHART_TYPES),
            "semantic_metric_count": len(semantic_layer.list_metrics()),
            "demo_count": len(DEMO_CATALOG),
            "gemini_models": {
                "planner": settings.gemini_planner_model,
                "coder": settings.gemini_coder_model,
                "fast": settings.gemini_fast_model,
                "vision": settings.gemini_vision_model,
                "transcribe": settings.gemini_transcribe_model,
                "tts": settings.gemini_tts_model,
            },
        }

    @app.get("/api/v1/demos")
    def list_demos() -> dict[str, Any]:
        return {"demos": DEMO_CATALOG}

    @app.get("/api/v1/metrics/dictionary")
    def get_metric_dictionary(industry_domain: str | None = None) -> dict[str, Any]:
        metrics = semantic_layer.list_metrics(industry_domain=industry_domain)
        return {
            "version": semantic_layer.version,
            "sha256": semantic_layer.dictionary_sha256,
            "count": len(metrics),
            "metrics": [
                {
                    "metric_id": m.metric_id,
                    "display_name": m.display_name,
                    "aliases": list(m.aliases),
                    "industry_domain": m.industry_domain,
                    "formula_expr": m.formula_expr,
                    "unit": m.unit,
                    "precision": m.precision,
                    "description": m.description,
                }
                for m in metrics
            ],
        }

    @app.post("/api/v1/sessions")
    def create_session(payload: CreateSessionPayload) -> dict[str, Any]:
        return store.create_session(title=payload.title, industry_domain=payload.industry_domain)

    @app.get("/api/v1/sessions")
    def list_sessions() -> dict[str, Any]:
        return {"sessions": store.list_sessions()}

    @app.get("/api/v1/sessions/{session_id}")
    def get_session(session_id: str) -> dict[str, Any]:
        try:
            return store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.delete("/api/v1/sessions/{session_id}")
    def delete_session(session_id: str) -> dict[str, Any]:
        deleted = store.delete_session(session_id)
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
        return {"deleted": True, "session_id": session_id}

    @app.put("/api/v1/sessions/{session_id}/pinned-charts")
    def update_pinned_charts(session_id: str, payload: PinChartsPayload) -> dict[str, Any]:
        try:
            return store.update_pinned_charts(session_id, payload.pinned_charts)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/v1/sessions/{session_id}/pinned-charts/add")
    def add_pinned_chart(session_id: str, payload: PinChartItemPayload) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        existing = [c for c in sess["pinned_charts"] if c.get("chart_id") != payload.chart_id]
        existing.append(payload.model_dump())
        return store.update_pinned_charts(session_id, existing)

    @app.delete("/api/v1/sessions/{session_id}/pinned-charts/{chart_id}")
    def remove_pinned_chart(session_id: str, chart_id: str) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        remaining = [c for c in sess["pinned_charts"] if c.get("chart_id") != chart_id]
        return store.update_pinned_charts(session_id, remaining)

    @app.post("/api/v1/sessions/{session_id}/load-demo")
    def load_demo(session_id: str, payload: LoadDemoPayload) -> dict[str, Any]:
        try:
            store.get_session(session_id)
            t_name, df, prov = _api_load_demo_dataset(payload.demo_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        saved = store.save_session_table(session_id, table_name=t_name, df=df, provenance=prov)
        return {"loaded": True, "demo_id": payload.demo_id, "table": saved}

    @app.post("/api/v1/privacy/preview-redact")
    async def privacy_preview_redact(
        file: Annotated[UploadFile, File()],
        apply_redaction: Annotated[bool, Form()] = False,
    ) -> dict[str, Any]:
        raw_bytes = await file.read()
        filename = file.filename or "upload.csv"
        try:
            df = load_tabular_bytes(filename, raw_bytes)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to parse tabular file: {exc}") from exc

        preview = preview_dataframe_pii_redaction(df, dataset_id=filename)
        if not apply_redaction:
            return {"mode": "preview", "preview": preview.to_dict()}

        res = apply_one_click_sha256_redaction(df, dataset_id=filename)
        return {
            "mode": "redacted",
            "preview": preview.to_dict(),
            "columns_hashed": list(res.columns_hashed),
            "values_hashed_count": res.values_hashed_count,
            "salt_fingerprint": res.salt_fingerprint,
            "post_scan_passed": res.post_scan_passed,
            "audit_summary": res.audit_summary,
            "sample_rows": res.redacted_df.head(5).to_dict(orient="records"),
        }

    @app.post("/api/v1/sessions/{session_id}/tables/upload")
    async def upload_session_table(
        session_id: str,
        file: Annotated[UploadFile, File()],
        auto_redact: Annotated[bool, Form()] = False,
        industry_domain: Annotated[str, Form()] = "user_uploaded",
    ) -> Any:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        raw_bytes = await file.read()
        filename = file.filename or "uploaded.csv"
        try:
            df = load_tabular_bytes(filename, raw_bytes)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Unsupported or invalid file: {exc}") from exc

        t_name = _api_sanitize_table_name(filename)
        preview = preview_dataframe_pii_redaction(df, dataset_id=t_name)
        redaction_summary = ""
        was_redacted = False

        if preview.has_pii and not auto_redact:
            return JSONResponse(
                status_code=422,
                content={
                    "error_code": "PII_DETECTED",
                    "message": "检测到未脱敏个人隐私字段或敏感模式，已阻断入库。请预览脱敏方案后勾选 auto_redact=true 执行本地一键 SHA-256 脱敏。",
                    "preview": preview.to_dict(),
                },
            )
        if preview.has_pii and auto_redact:
            red_res = apply_one_click_sha256_redaction(df, dataset_id=t_name)
            df = red_res.redacted_df
            was_redacted = True
            redaction_summary = red_res.audit_summary

        prov = build_provenance_record(
            df,
            dataset_id=t_name,
            industry_domain=industry_domain,
            source_category=(
                "Class-A (Locally SHA-256 Anonymized Upload)"
                if was_redacted
                else "Class-A (Zero-PII Verified User Upload)"
            ),
            source_description=f"用户上传文件 {filename}" + (f" ({redaction_summary})" if redaction_summary else ""),
            time_span="用户上传实时快照",
            acquisition_method=f"POST /api/v1/sessions/{session_id}/tables/upload",
        )
        saved = store.save_session_table(
            session_id,
            table_name=t_name,
            df=df,
            provenance=prov,
            pii_redacted=was_redacted,
        )
        return {
            "uploaded": True,
            "pii_redacted": was_redacted,
            "redaction_summary": redaction_summary,
            "table": saved,
        }

    @app.post("/api/v1/sessions/{session_id}/analyze/stream")
    def analyze_stream_sse(session_id: str, payload: AnalyzeRequestPayload) -> StreamingResponse:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        def _sse_generator() -> Iterator[str]:
            try:
                for frame in _api_run_analysis_frames(
                    store,
                    agent,
                    session_id,
                    question=payload.question,
                    demo_id=payload.demo_id,
                ):
                    yield f"event: {frame['event']}\ndata: {json.dumps(frame, ensure_ascii=False, default=str)}\n\n"
            except PIIComplianceError as exc:
                err_frame = _api_make_frame("error", 999, {"error_code": "PII_BLOCKED", "detail": str(exc)})
                yield f"event: error\ndata: {json.dumps(err_frame, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            _sse_generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.websocket("/api/v1/ws/sessions/{session_id}")
    async def analyze_websocket(websocket: WebSocket, session_id: str) -> None:
        await websocket.accept()
        try:
            store.get_session(session_id)
        except KeyError:
            await websocket.send_json(_api_make_frame("error", 0, {"detail": f"Session not found: {session_id}"}))
            await websocket.close(code=4404)
            return

        try:
            while True:
                msg = await websocket.receive_json()
                action = str(msg.get("action", "analyze"))
                if action == "ping":
                    await websocket.send_json(_api_make_frame("pong", 0, {"session_id": session_id}))
                    continue
                if action == "analyze":
                    question = str(msg.get("question", "")).strip()
                    demo_id = msg.get("demo_id")
                    if not question:
                        await websocket.send_json(_api_make_frame("error", 0, {"detail": "question is required"}))
                        continue
                    for frame in _api_run_analysis_frames(
                        store,
                        agent,
                        session_id,
                        question=question,
                        demo_id=demo_id,
                    ):
                        await websocket.send_json(frame)
                else:
                    await websocket.send_json(_api_make_frame("error", 0, {"detail": f"Unknown action: {action}"}))
        except WebSocketDisconnect:
            return

    @app.post("/api/v1/sessions/{session_id}/what-if")
    def run_session_what_if(session_id: str, payload: WhatIfRequestPayload) -> dict[str, Any]:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        loaded = store.load_session_dataframes(session_id)
        pnl_df: pd.DataFrame | None = None
        dataset_id = "SYNTH_CHANNEL_PNL_V12"
        for t_name, df, _ in loaded:
            if {"gross_amount", "net_amount", "cogs"} <= set(df.columns):
                pnl_df = df
                dataset_id = t_name
                break
        if pnl_df is None:
            pnl_df, _ = generate_channel_pnl_benchmark(seed=42)

        if payload.instruction.strip():
            levers = parse_what_if_instruction(payload.instruction)
        else:
            levers = WhatIfLeverSpec(
                asp_delta_pct=payload.asp_delta_pct,
                volume_delta_pct=payload.volume_delta_pct,
                price_elasticity=payload.price_elasticity,
                drop_bottom_n_pct_groups=payload.drop_bottom_n_pct_groups,
                drop_group_col=payload.drop_group_col,
                cogs_delta_pct=payload.cogs_delta_pct,
                marketing_spend_delta_pct=payload.marketing_spend_delta_pct,
                fixed_cost_delta_pct=payload.fixed_cost_delta_pct,
                return_rate_delta_pct_pts=payload.return_rate_delta_pct_pts,
                subsidy_rate_delta_pct_pts=payload.subsidy_rate_delta_pct_pts,
            )

        with StatefulWhatIfSession(pnl_df, dataset_id=dataset_id, semantic_layer=semantic_layer) as sess:
            turn = sess.apply_levers(
                levers,
                scenario_name="interactive_what_if",
                instruction=payload.instruction or "slider_update",
            )
            tornado_df = sess.run_one_way_sensitivity(swing_pct=5.0, price_elasticity=levers.price_elasticity)

        wf_chart = build_waterfall_attribution_chart(
            turn.baseline_metrics["net_profit"],
            turn.profit_bridge,
            turn.scenario_metrics["net_profit"],
        )
        tor_chart = build_sensitivity_tornado_chart(tornado_df)
        # Dynamic 5-year DCF valuation linked to scenario annual net profit & WACC slider
        wacc_dec = max(0.04, min(0.30, payload.wacc_pct / 100.0))
        term_g = min(0.03, wacc_dec - 0.01)
        base_fcf = max(500_000.0, float(turn.scenario_metrics["net_profit"]) * 0.85)
        projected_fcfs = [round(base_fcf * ((1.10) ** yr), 2) for yr in range(5)]
        dcf_res = compute_dcf_valuation(
            initial_investment=5_000_000.0,
            projected_fcfs=projected_fcfs,
            wacc=wacc_dec,
            terminal_growth_rate=term_g,
        )
        return {
            "dataset_id": dataset_id,
            "baseline_metrics": turn.baseline_metrics,
            "scenario_metrics": turn.scenario_metrics,
            "deltas": turn.deltas,
            "profit_bridge": turn.profit_bridge,
            "profit_bridge_closure_ok": turn.profit_bridge_closure_ok,
            "dropped_groups": list(turn.dropped_groups),
            "elasticity_volume_impact_pct": turn.elasticity_volume_impact_pct,
            "dcf_valuation": {
                "wacc_pct": round(wacc_dec * 100.0, 2),
                "terminal_growth_pct": round(term_g * 100.0, 2),
                "enterprise_value": dcf_res.enterprise_value,
                "npv": dcf_res.npv,
                "decision": "GO (NPV > 0)" if dcf_res.npv > 0 else "NO-GO (NPV <= 0)",
            },
            "summary_markdown": turn.summary_markdown,
            "waterfall_chart": {
                "chart_id": wf_chart.chart_id,
                "chart_type": wf_chart.chart_type,
                "title": wf_chart.title,
                "figure_json": wf_chart.figure_json,
                "insights": list(wf_chart.insights),
            },
            "tornado_chart": {
                "chart_id": tor_chart.chart_id,
                "chart_type": tor_chart.chart_type,
                "title": tor_chart.title,
                "figure_json": tor_chart.figure_json,
                "insights": list(tor_chart.insights),
            },
        }

    @app.post("/api/v1/sessions/{session_id}/exports")
    def create_session_exports(session_id: str, payload: ExportRequestPayload) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        loaded = store.load_session_dataframes(session_id)
        if not loaded:
            t_name, df_demo, prov_demo = _api_load_demo_dataset("store_anomaly_radar")
            store.save_session_table(session_id, table_name=t_name, df=df_demo, provenance=prov_demo)
            loaded = store.load_session_dataframes(session_id)

        assistant_msgs = [m for m in sess["messages"] if m["role"] == "assistant"]
        latest_msg = assistant_msgs[-1] if assistant_msgs else None
        kpis = (latest_msg["metrics"] if latest_msg and latest_msg["metrics"] else {"tables_loaded": len(loaded)})
        tables_map = {t_name: df for t_name, df, _ in loaded}
        primary_name, primary_df, _ = loaded[0]
        charts = auto_generate_executive_charts(primary_df, question=sess["title"], dataset_id=primary_name)
        prov_notes = [
            f"{p.get('dataset_id', t_name)}: {p.get('source_category', 'Class-A')} ({p.get('row_count')}x{p.get('column_count')})"
            for t_name, _, p in loaded
        ]

        exp_req = ExportBundleRequest(
            title=payload.title or sess["title"],
            subtitle=f"会话 {session_id} · Business Analysis Agent {api_version} 四格式商业交付包",
            industry_domain=sess["industry_domain"],
            executive_summary=(
                latest_msg["content"][:420]
                if latest_msg and latest_msg["content"]
                else f"基于 {len(loaded)} 张零隐私合规业务表自动生成的综合性商业分析报告。"
            ),
            kpi_cards={k: v for k, v in list(kpis.items())[:6]},
            key_findings=[f"{k}: {v}" for k, v in list(kpis.items())[:6]] or ["已完成受控沙箱量化实算与勾稽审计。"],
            action_recommendations=[
                "基于高管交互看板与动态公式 Excel 模型持续跟踪核心 KPI 敏感性边界。",
                "结合双引擎异常雷达与 What-If 推演结果推进低效单元整改与定价优化。",
            ],
            charts=charts,
            tables=tables_map,
            provenance_notes=prov_notes,
            audit_verdict=(latest_msg["audit_verdict"] if latest_msg and latest_msg["audit_verdict"] else "AUDIT_PASSED"),
            version=api_version,
        )

        out_dir = store.exports_dir / f"{session_id}_{int(time.time())}"
        bundle = export_all_four_deliverables(
            exp_req,
            out_dir,
            file_prefix=session_id,
            offline_plotlyjs=payload.offline_plotlyjs,
            include_pdf=payload.include_pdf,
        )
        registered: list[dict[str, Any]] = []
        for art in (bundle.html, bundle.pdf, bundle.pptx, bundle.excel):
            if art is not None:
                registered.append(
                    store.register_export(
                        session_id,
                        format_name=art.format_name,
                        file_path=art.file_path,
                        size_bytes=art.size_bytes,
                        sha256=art.sha256,
                    )
                )
        return {
            "session_id": session_id,
            "export_count": len(registered),
            "total_size_bytes": bundle.total_size_bytes,
            "exports": registered,
        }

    @app.get("/api/v1/system/discovery")
    def system_discovery() -> dict[str, Any]:
        lan_ips = _api_detect_lan_ipv4_addresses()
        return {
            "version": api_version,
            "zero_pii_redline": True,
            "lan_ipv4_addresses": lan_ips,
            "android_emulator_host": "10.0.2.2",
            "morphologies": {
                "morphology_a": "Three-Pane Web Workbench + PyWebView Edge WebView2 Windows Native Desktop App",
                "morphology_b": "Flutter 3.50 Cross-Platform Native Client (Android APK + Web PWA / Windows)",
            },
            "shared_workspace_db": str(store.db_path.name),
            "session_count": len(store.list_sessions()),
        }

    @app.get("/api/v1/sessions/{session_id}/sync-bundle")
    def get_session_sync_bundle(session_id: str) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        enriched_exports = [
            {
                **exp,
                "download_url": f"/api/v1/exports/{exp['export_id']}/download",
            }
            for exp in sess.get("exports", [])
        ]
        return {
            "session_id": sess["session_id"],
            "title": sess["title"],
            "industry_domain": sess["industry_domain"],
            "created_at": sess["created_at"],
            "updated_at": sess["updated_at"],
            "sync_fingerprint": _api_compute_sync_fingerprint(sess),
            "counts": {
                "tables": len(sess.get("tables", [])),
                "messages": len(sess.get("messages", [])),
                "pinned_charts": len(sess.get("pinned_charts", [])),
                "exports": len(enriched_exports),
            },
            "tables": sess.get("tables", []),
            "messages": sess.get("messages", []),
            "pinned_charts": sess.get("pinned_charts", []),
            "exports": enriched_exports,
        }

    @app.get("/api/v1/sessions/{session_id}/exports")
    def list_session_exports(session_id: str) -> dict[str, Any]:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        items = [
            {
                **exp,
                "download_url": f"/api/v1/exports/{exp['export_id']}/download",
            }
            for exp in store.list_exports(session_id)
        ]
        return {"session_id": session_id, "count": len(items), "exports": items}

    @app.post("/api/v1/sessions/{session_id}/vision/extract")
    async def vision_extract_filing(
        session_id: str,
        file: Annotated[UploadFile | None, File()] = None,
        use_demo_screenshot: Annotated[bool, Form()] = False,
        prompt_hint: Annotated[str, Form()] = "提取图片中的财报或图表结构化数据表并进行财务沙箱复算。",
        save_to_session: Annotated[bool, Form()] = True,
        allow_online: Annotated[bool, Form()] = False,
    ) -> Any:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        if file is not None and not use_demo_screenshot:
            raw_img = await file.read()
            ds_id = _api_sanitize_table_name(file.filename or "vision_filing.png")
        else:
            raw_img, _, _ = generate_synthetic_filing_chart_image()
            ds_id = "synth_filing_screenshot_v32"

        try:
            v_res = extract_table_from_filing_image(
                raw_img,
                dataset_id=ds_id,
                prompt_hint=prompt_hint,
                allow_online=allow_online,
                settings=settings,
            )
        except PIIComplianceError as exc:
            return JSONResponse(
                status_code=422,
                content={"error_code": "PII_DETECTED", "message": str(exc)},
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        saved_table: dict[str, Any] | None = None
        if save_to_session:
            saved_table = store.save_session_table(
                session_id,
                table_name=ds_id,
                df=v_res.extracted_df,
                provenance=v_res.provenance,
                pii_redacted=False,
            )
            store.append_message(
                session_id,
                role="assistant",
                content=v_res.summary_markdown,
                metrics=v_res.sandbox_verified_metrics,
                audit_verdict="AUDIT_PASSED",
            )

        return {
            "session_id": session_id,
            "dataset_id": v_res.dataset_id,
            "engine_mode": v_res.engine_mode,
            "model_used": v_res.model_used,
            "image_format": v_res.image_format,
            "image_width": v_res.image_width,
            "image_height": v_res.image_height,
            "image_sha256": v_res.image_sha256,
            "chart_or_table_type": v_res.chart_or_table_type,
            "columns": [str(c) for c in v_res.extracted_df.columns],
            "rows": v_res.extracted_df.to_dict(orient="records"),
            "sandbox_verified_metrics": v_res.sandbox_verified_metrics,
            "sandbox_stdout": v_res.sandbox_stdout,
            "zero_pii_passed": v_res.zero_pii_passed,
            "summary_markdown": v_res.summary_markdown,
            "saved_table": saved_table,
        }

    @app.post("/api/v1/sessions/{session_id}/voice/query")
    async def voice_bi_query(
        session_id: str,
        file: Annotated[UploadFile | None, File()] = None,
        transcript_hint: Annotated[str, Form()] = "",
        run_analysis: Annotated[bool, Form()] = True,
        allow_online: Annotated[bool, Form()] = False,
    ) -> Any:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        audio_bytes = await file.read() if file is not None else None
        mime = (file.content_type if file and file.content_type else "audio/wav")
        try:
            t_res = transcribe_voice_bi_query(
                audio_bytes,
                mime_type=mime,
                transcript_hint=transcript_hint,
                allow_online=allow_online,
                settings=settings,
            )
        except PIIComplianceError as exc:
            return JSONResponse(
                status_code=422,
                content={"error_code": "PII_DETECTED", "message": str(exc)},
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        analysis_summary: dict[str, Any] | None = None
        if run_analysis:
            frames = list(
                _api_run_analysis_frames(
                    store,
                    agent,
                    session_id,
                    question=t_res.normalized_bi_question,
                )
            )
            rep_frame = next((f for f in frames if f["event"] == "report"), None)
            done_frame = next((f for f in frames if f["event"] == "done"), None)
            analysis_summary = {
                "audit_verdict": done_frame["data"].get("audit_verdict", "AUDIT_PASSED") if done_frame else "AUDIT_PASSED",
                "chart_count": done_frame["data"].get("chart_count", 0) if done_frame else 0,
                "computed_metrics": rep_frame["data"].get("computed_metrics", {}) if rep_frame else {},
                "report_markdown": rep_frame["data"].get("markdown", "") if rep_frame else "",
            }

        return {
            "session_id": session_id,
            "transcript": t_res.transcript,
            "normalized_bi_question": t_res.normalized_bi_question,
            "detected_language": t_res.detected_language,
            "duration_seconds": t_res.duration_seconds,
            "sample_rate_hz": t_res.sample_rate_hz,
            "audio_sha256": t_res.audio_sha256,
            "engine_mode": t_res.engine_mode,
            "model_used": t_res.model_used,
            "zero_pii_passed": t_res.zero_pii_passed,
            "analysis_summary": analysis_summary,
        }

    @app.post("/api/v1/sessions/{session_id}/voice/briefing")
    def create_voice_executive_briefing(
        session_id: str,
        payload: VoiceBriefingRequestPayload,
    ) -> Any:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        assistant_msgs = [m for m in sess["messages"] if m["role"] == "assistant"]
        latest_msg = assistant_msgs[-1] if assistant_msgs else None
        metrics = latest_msg["metrics"] if latest_msg and latest_msg["metrics"] else {"tables_loaded": len(sess["tables"])}
        summary_text = latest_msg["content"] if latest_msg else ""
        verdict = latest_msg["audit_verdict"] if latest_msg and latest_msg["audit_verdict"] else "AUDIT_PASSED"

        try:
            art = synthesize_executive_voice_briefing(
                title=payload.title or sess["title"],
                metrics=metrics,
                summary_text=summary_text,
                custom_script=payload.custom_script,
                audit_verdict=verdict,
                voice=payload.voice,
                style=payload.style,
                allow_online=payload.allow_online,
                settings=settings,
            )
        except PIIComplianceError as exc:
            return JSONResponse(
                status_code=422,
                content={"error_code": "PII_DETECTED", "message": str(exc)},
            )

        out_dir = store.exports_dir / f"{session_id}_voice_{int(time.time())}"
        out_dir.mkdir(parents=True, exist_ok=True)
        wav_path = out_dir / f"{session_id}_executive_briefing.wav"
        wav_path.write_bytes(art.wav_bytes)
        reg = store.register_export(
            session_id,
            format_name="wav",
            file_path=wav_path,
            size_bytes=art.size_bytes,
            sha256=art.sha256[:16],
        )
        return {
            "session_id": session_id,
            "export_id": reg["export_id"],
            "filename": reg["filename"],
            "download_url": f"/api/v1/exports/{reg['export_id']}/download",
            "size_bytes": art.size_bytes,
            "sha256": art.sha256,
            "duration_seconds": art.duration_seconds,
            "sample_rate_hz": art.sample_rate_hz,
            "voice_name": art.voice_name,
            "engine_mode": art.engine_mode,
            "model_used": art.model_used,
            "zero_pii_passed": art.zero_pii_passed,
            "script_text": art.script_text,
            "audio_base64": base64.b64encode(art.wav_bytes).decode("ascii"),
        }

    @app.post("/api/v1/sessions/{session_id}/evaluate")
    def evaluate_session_report(
        session_id: str,
        payload: EvaluateReportPayload,
    ) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        assistant_msgs = [m for m in sess["messages"] if m["role"] == "assistant"]
        latest = assistant_msgs[-1] if assistant_msgs else None
        report_md = (
            payload.report_markdown
            if payload.report_markdown is not None
            else (latest["content"] if latest else f"# {sess['title']}\n尚无分析报告内容。")
        )
        metrics = (
            payload.computed_metrics
            if payload.computed_metrics is not None
            else (latest["metrics"] if latest and latest["metrics"] else {})
        )
        verdict = (
            payload.audit_verdict
            if payload.audit_verdict is not None
            else (latest["audit_verdict"] if latest and latest["audit_verdict"] else "AUDIT_PASSED")
        )
        case = EvaluationCaseInput(
            case_id=f"eval_{session_id}",
            title=payload.title or sess["title"],
            report_markdown=report_md,
            computed_metrics=metrics,
            audit_verdict=verdict,
        )
        res = evaluate_business_report(case, allow_online=payload.allow_online, settings=settings)
        return {"session_id": session_id, "evaluation": res.to_dict()}

    @app.get("/api/v1/evaluation/golden-benchmark")
    def run_golden_evaluation_benchmark(allow_online: bool = False) -> dict[str, Any]:
        summary = run_batch_evaluation_harness(allow_online=allow_online, settings=settings)
        return {
            "total_cases": summary.total_cases,
            "passed_cases": summary.passed_cases,
            "pass_rate_pct": summary.pass_rate_pct,
            "mean_overall_score_5pt": summary.mean_overall_score_5pt,
            "mean_gold_score_5pt": summary.mean_gold_score_5pt,
            "mean_weak_score_5pt": summary.mean_weak_score_5pt,
            "gold_vs_weak_margin": summary.gold_vs_weak_margin,
            "pii_violation_recall_pct": summary.pii_violation_recall_pct,
            "results": [r.to_dict() for r in summary.results],
        }

    @app.post("/api/v1/benchmarks/million-row")
    def run_million_row_benchmark_api(payload: MillionRowBenchmarkPayload) -> dict[str, Any]:
        bm = run_million_row_duckdb_benchmark(row_count=payload.row_count, threads=payload.threads)
        return {
            "dataset_id": bm.dataset_id,
            "row_count": bm.row_count,
            "generation_elapsed_ms": bm.generation_elapsed_ms,
            "query_elapsed_ms": bm.query_elapsed_ms,
            "rows_per_second": bm.rows_per_second,
            "total_gross_gmv": bm.total_gross_gmv,
            "total_net_revenue": bm.total_net_revenue,
            "effective_subsidy_rate_pct": bm.effective_subsidy_rate_pct,
            "accounting_closed": bm.accounting_closed,
            "zero_pii_passed": bm.zero_pii_passed,
            "group_count": len(bm.region_channel_summary),
            "top_groups": bm.region_channel_summary[:5],
        }

    @app.get("/api/v1/exports/{export_id}/download")
    def download_export(export_id: str) -> FileResponse:
        try:
            meta = store.get_export(export_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        fp = Path(meta["file_path"])
        if not fp.exists():
            raise HTTPException(status_code=404, detail=f"Export file missing on disk: {fp.name}")
        media_map = {
            "html": "text/html; charset=utf-8",
            "pdf": "application/pdf",
            "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "wav": "audio/wav",
        }
        return FileResponse(
            path=str(fp),
            filename=fp.name,
            media_type=media_map.get(meta["format_name"], "application/octet-stream"),
            headers={"X-Content-SHA256": meta["sha256"]},
        )

    return app


__all__ = [
    "DEMO_CATALOG",
    "create_app",
]
