"""Five-Stage Code-Act Business Analysis Pipeline with Self-Healing & Critic Audit.

Stages:
0. Zero-PII & Data Provenance Gate (`load_compliant_business_table`)
1. Automated Data Hygiene & Lead Planner (`profile_and_clean_dataset` + `AnalysisPlan`)
2. Code-Act Analyst + Stateful DuckDB/Python Sandbox + Self-Healing Retry Loop
3. Critic Numerical Reconciliation & Output Privacy Auditor
4. Pyramid-Principle Consulting Report Synthesizer
"""

import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from ba_agent.analytics.anomaly_radar import (
    generate_store_anomaly_radar_benchmark,
    run_anomaly_radar,
)
from ba_agent.analytics.causal_inference import (
    compute_ab_sample_size_mde,
    compute_price_elasticity,
    evaluate_store_cannibalization_did,
    run_ab_test_continuous,
    run_ab_test_proportion,
)
from ba_agent.analytics.customer_lifecycle import (
    compute_cohort_retention_and_ltv,
    compute_pareto_gini_concentration,
    compute_rfm_segmentation,
)
from ba_agent.analytics.finance_risk_rootcause import (
    analyze_three_statements_and_dupont,
    run_adtributor_root_cause,
    run_monte_carlo_npv_irr,
)
from ba_agent.analytics.forecasting_ml import (
    forecast_seasonal_time_series,
    train_churn_prediction_with_shap,
    train_lightgbm_demand_with_shap,
)
from ba_agent.analytics.what_if_simulator import (
    StatefulWhatIfSession,
    WhatIfLeverSpec,
    parse_what_if_instruction,
    simulate_what_if_dataframe,
)
from ba_agent.compliance.privacy_guard import (
    PII_VALUE_PATTERNS,
    DataProvenanceRecord,
)
from ba_agent.config import AgentSettings
from ba_agent.eda.data_hygiene import (
    DataHygieneReport,
    load_compliant_business_table,
    profile_and_clean_dataset,
)
from ba_agent.export.deliverables import (
    ExportBundleRequest,
    build_demo_export_request,
    export_all_four_deliverables,
    export_executive_pptx_deck,
    export_formula_excel_workbook,
    export_interactive_html_dashboard,
    export_publication_pdf_report,
)
from ba_agent.intel.market_rag import (
    HybridResearchKnowledgeBase,
    MarketIntelligenceClient,
    audit_citations_integrity,
    estimate_tam_sam_som,
)
from ba_agent.llm.gemini_client import GeminiInteractionsClient
from ba_agent.prompts.loader import PromptRegistry
from ba_agent.sandbox.executor import StatefulCodeSandbox
from ba_agent.semantic.metric_layer import SemanticMetricLayer
from ba_agent.viz.plotly_engine import (
    SUPPORTED_CHART_TYPES,
    auto_generate_executive_charts,
    build_cohort_retention_heatmap,
    build_conversion_funnel_chart,
    build_dupont_treemap_chart,
    build_forecast_confidence_band_chart,
    build_monte_carlo_histogram_chart,
    build_rfm_bubble_quadrant_chart,
    build_sensitivity_tornado_chart,
    build_shap_attribution_bar_chart,
    build_store_competition_scatter_chart,
    build_waterfall_attribution_chart,
    recommend_chart_types,
)

CODE_BLOCK_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


@dataclass(frozen=True)
class TableInputSpec:
    """Input dataset wrapper carrying mandatory provenance metadata and hygiene rules."""

    table_name: str
    source: pd.DataFrame | str | Path
    industry_domain: str
    source_category: str
    source_description: str
    time_span: str
    acquisition_method: str
    primary_key: str | None = None
    critical_not_null_cols: tuple[str, ...] = ()
    non_negative_cols: tuple[str, ...] = ()
    date_cols: tuple[str, ...] = ()
    iqr_outlier_cols: tuple[str, ...] = ()


@dataclass(frozen=True)
class AnalysisPlan:
    """Structured MECE plan produced by the Orchestrator stage."""

    question: str
    industry_domain: str
    hypotheses: list[str]
    target_tables: list[str]


@dataclass(frozen=True)
class CodeActAttemptRecord:
    """Execution trace of a single Code-Act generation and sandbox run attempt."""

    attempt: int
    code: str
    success: bool
    stdout: str
    error_type: str | None
    traceback_excerpt: str | None
    elapsed_ms: float


@dataclass(frozen=True)
class CriticAuditReport:
    """Independent audit verdict produced by the Critic & Privacy Auditor stage."""

    verdict: str
    zero_pii_passed: bool
    accounting_closed: bool
    metrics_verified: int
    checks_passed: list[str]
    issues: list[str]


@dataclass(frozen=True)
class AgentPipelineResult:
    """Complete deliverable bundle returned by `CodeActBusinessAgent.analyze()`."""

    version: str
    plan: AnalysisPlan
    provenance_records: list[DataProvenanceRecord]
    hygiene_reports: dict[str, DataHygieneReport]
    code_attempts: list[CodeActAttemptRecord]
    computed_metrics: dict[str, Any]
    audit_report: CriticAuditReport
    executive_report_markdown: str
    used_self_healing: bool


CodeGeneratorFn = Callable[
    [str, AnalysisPlan, dict[str, list[str]], str | None, int],
    str,
]


def extract_python_code(raw_response: str) -> str:
    """Extract executable Python source from Markdown code fences or raw response."""
    match = CODE_BLOCK_RE.search(raw_response)
    if match:
        return match.group(1).strip()
    return raw_response.strip()


def classify_industry_domain(question: str, schemas: dict[str, list[str]]) -> str:
    """Classify business problem into one of the core industry/analytical domains."""
    all_cols = {c.lower() for cols in schemas.values() for c in cols}
    q_lower = question.lower()

    if any(
        k in q_lower
        for k in (
            "异常雷达",
            "异常巡检",
            "孤立森林",
            "isolation forest",
            "3-sigma",
            "3sigma",
            "plotly",
            "可视化图表",
            "瀑布图",
            "漏斗图",
            "热力图",
            "龙卷风图",
            "散点图",
        )
    ):
        return "visual_anomaly_radar"
    if any(
        k in q_lower
        for k in (
            "what-if",
            "whatif",
            "反事实",
            "沙盘",
            "情景模拟",
            "砍掉末位",
            "低效渠道",
            "指标口径",
            "指标语义",
            "语义层",
            "口径字典",
        )
    ):
        return "what_if_semantic_simulation"
    if any(
        k in q_lower
        for k in ("竞品", "行业研报", "招股书", "财报对标", "同行", "市场空间", "tam", "sam", "som", "知识库", "rag", "溯源")
    ) or {"store_count", "store_op_margin_pct", "roe_pct"} <= all_cols:
        return "market_intel_rag"
    if any(
        k in q_lower
        for k in ("杜邦", "dupont", "三表", "蒙特卡洛", "monte carlo", "根因", "下钻", "异动", "adtributor", "root cause")
    ) or {"baseline_revenue", "actual_revenue"} <= all_cols:
        return "finance_risk_rootcause"
    if any(
        k in q_lower
        for k in ("留存", "同期群", "cohort", "rfm", "ltv", "生命周期", "帕累托", "基尼", "沉睡", "复购")
    ):
        return "customer_lifecycle_growth"
    if any(
        k in q_lower
        for k in ("a/b", "ab实验", "显著性", "因果", "双重差分", "did", "分流", "cannibalization", "价格弹性")
    ) or {"is_exposed_nearby", "is_post"} <= all_cols or {"variant", "net_order_value"} <= all_cols:
        return "causal_ab_experiment_did"
    if any(
        k in q_lower
        for k in ("sarimax", "时间序列", "lightgbm", "shap", "流失预警", "churn", "销量预测", "杯量预测")
    ) or {"promo_discount_pct", "daily_cups"} <= all_cols or "churned_30d" in all_cols:
        return "forecasting_ml_shap"
    if {"cups_curr", "tenure_months"} <= all_cols or any(
        k in q_lower for k in ("门店", "杯量", "同店", "sssg", "零售", "store")
    ):
        return "chain_retail_fb"
    if {"impressions", "ad_spend", "return_rate"} <= all_cols or any(
        k in q_lower for k in ("roas", "投流", "退货率", "电商", "直播", "channel")
    ):
        return "ecommerce_omnichannel"
    if {"starting_mrr", "expansion_mrr"} <= all_cols or any(
        k in q_lower for k in ("saas", "arr", "mrr", "ndr", "订阅")
    ):
        return "saas_subscription"
    if any(k in q_lower for k in ("产线", "制造业", "量本利", "库存周转", "cvp", "ccc")):
        return "manufacturing_supply_chain"
    if any(k in q_lower for k in ("dcf", "npv", "估值", "折现", "财报")):
        return "corporate_finance_strategy"
    return "omnichannel_operations_general"


def build_default_mece_hypotheses(industry: str) -> list[str]:
    """Generate structured MECE analytical hypotheses tailored to the detected industry."""
    mapping = {
        "visual_anomaly_radar": [
            "H1 (双引擎异常检出): 联合 3-Sigma 单维极值检测与 Isolation Forest 多维结构异常检测，捕获单指标骤降/激增与跨指标利润倒挂；",
            "H2 (健康度与优先级分级): 按双引擎交叉确认输出 CRITICAL/HIGH/MEDIUM 预警清单及 0-100 经营健康评分；",
            "H3 (场景化高管图表): 自动匹配生成标准化 Plotly 交互图表 JSON 工件并提炼可落地业务洞察。",
        ],
        "what_if_semantic_simulation": [
            "H1 (标准口径统一): 所有核心经营指标（毛 GMV、净营收、经营利润、净 ROAS）必须通过企业 YAML 指标语义层统一编译执行并校验护栏；",
            "H2 (反事实净利桥闭环): 裁剪低效分组、调价/补贴、销量弹性/退货率与成本/投放杠杆的利润桥之和必须精确闭合(误差 <= 0.01 RMB)；",
            "H3 (弹性与风险约束): 调价情景下若提供价格弹性系数，必须同步测算销量自然回落效应，避免静态线性高估净利增量。",
        ],
        "market_intel_rag": [
            "H1 (同行财务与门店对标): 目标企业与主要竞品在门店规模、毛利率、单店经营利润率、SSSG 与 ROE 上的核心差距何在？",
            "H2 (赛道空间与层级约束): TAM -> SAM -> SOM 市场空间测算是否满足严格单调层级(0 <= SOM <= SAM <= TAM)？",
            "H3 (证据溯源与零隐私审计): 全部外部情报与本地研报 RAG 片段是否均绑定有效 URL 或 `#chunk-N` 锚点且零未脱敏隐私泄露？",
        ],
        "finance_risk_rootcause": [
            "H1 (维度惊奇度定位): 在区域、渠道、品类与城市线级等多维组合中，哪个维度的分布偏移 Jensen-Shannon 散度(Surprise)最高？",
            "H2 (解释力与交叉罪魁祸首): 哪个单维及二维交叉切片(如 East × Delivery)贡献了最高比例的总异动解释力(Explanatory Power)？",
            "H3 (财务风险与概率边界): 若涉及财务与投资决策，三表勾稽与五因子杜邦是否闭合？10,000次蒙特卡洛下的 P5 极端回撤(VaR)与盈利概率是否可控？",
        ],
        "forecasting_ml_shap": [
            "H1 (样本外泛化精度): 必须采用时间先后切分(Holdout Backtest)校验预测 MAPE/RMSE 或流失分类 ROC-AUC，杜绝仅用训练集拟合度夸大预测能力；",
            "H2 (置信边界与风险缓冲): 销量/营收预测需同步输出 80% 与 95% 置信区间供供应链安全库存测算；",
            "H3 (SHAP 可解释驱动因子): 量化拆解促销折扣、天气降雨、星期效应或客诉/未购天数对预测结果的正负向边际贡献(TreeSHAP)。",
        ],
        "causal_ab_experiment_did": [
            "H1 (前置统计假设与功效检验): 实验指标是否满足正态分布与方差齐性？样本量是否达到 80% 统计功效(Power)以防将随机噪音误判为真实增长？",
            "H2 (因果净效应隔离): 在扣除同期季节性/大盘自然波动（对照组趋势）后，策略/加密开店的净因果效应(DID / Lift)与 95% 置信区间是否统计显著(p < 0.05)？",
        ],
        "customer_lifecycle_growth": [
            "H1 (同期群留存与衰减): 各获客月度 Cohort 的次月/三月留存衰减速度(lambda)与 12 个月预测累计 LTV 是否覆盖获客成本？",
            "H2 (RFM 价值分层与预警): 高净值核心客(Champions)贡献了多大营收占比？存在多少高价值沉睡预警客(At-Risk)与高补贴低毛利羊毛客？",
            "H3 (帕累托与基尼风险): 头部 20% 客户的营收占比与基尼系数是否显示出过度依赖少数大客的集中度风险？",
        ],
        "chain_retail_fb": [
            "H1 (数据质量与口径): 原始流水是否存在重复单、异常负金额废单或未满12个月新店混入同店口径？",
            "H2 (量价与区域归因): 核心营收与毛利波动是由单店杯量/单量变化驱动，还是由折扣补贴导致的实收ASP下滑驱动？",
            "H3 (渠道与离群结构): 小程序自提、外卖与堂食渠道的净实收贡献及大额团单离群占比如何分布？",
        ],
        "ecommerce_omnichannel": [
            "H1 (漏斗转化效率): 各投放渠道从曝光到点击(CTR)再到下单(CVR)的转化瓶颈位于哪一环？",
            "H2 (退货侵蚀效应): 高毛ROAS渠道（如短视频直播）在扣除退货率与商品成本后，净实收ROAS与净边际贡献是否为正？",
        ],
        "saas_subscription": [
            "H1 (经常性收入留存): 存量客户增购(Expansion)能否覆盖流失(Churn)，NDR是否维持在100%健康线以上？",
            "H2 (客户分层结构): 不同订阅等级(Pro/Enterprise/Strategic)的MRR贡献集中度与流失风险如何？",
        ],
    }
    return mapping.get(
        industry,
        [
            "H1 (数据治理核验): 剔除重复主键、缺失日期与负值废单后，有效样本留存率与勾稽关系是否闭合？",
            "H2 (核心指标拆解): 核心经营规模、均值/中位数分布、Top区域/渠道贡献度及离群值影响有多大？",
        ],
    )


def synthesize_deterministic_analysis_code(
    question: str,
    plan: AnalysisPlan,
    schemas: dict[str, list[str]],
    error_feedback: str | None,
    attempt: int,
) -> str:
    """Built-in deterministic Code-Act Python+DuckDB code synthesizer (offline & fallback mode)."""
    _ = (question, error_feedback, attempt)
    primary_table = plan.target_tables[0]
    cols = set(schemas[primary_table])

    if plan.industry_domain == "visual_anomaly_radar":
        return f'''```python
radar_rep = run_anomaly_radar({primary_table}, dataset_id={primary_table!r})
charts = auto_generate_executive_charts({primary_table}, question={question!r}, dataset_id={primary_table!r})
ANALYSIS_METRICS = {{
    "radar_total_rows": radar_rep.total_rows,
    "radar_sigma_flagged": radar_rep.sigma_flagged_count,
    "radar_iforest_flagged": radar_rep.iforest_flagged_count,
    "radar_critical_both_flagged": radar_rep.both_flagged_count,
    "radar_unique_anomalies": radar_rep.total_unique_anomalies,
    "radar_health_score": radar_rep.health_score,
    "generated_chart_count": len(charts),
    "generated_chart_types": ",".join(c.chart_type for c in charts),
}}
print(radar_rep.summary_markdown)
print("\\n=== Generated Executive Plotly Charts ===")
for ch in charts:
    print(f"- {{ch.chart_type}} | {{ch.title}} | traces={{ch.trace_count}} | json_bytes={{len(ch.figure_json)}}")
    for ins in ch.insights:
        print(f"    * {{ins}}")
```'''

    if plan.industry_domain == "what_if_semantic_simulation" and {
        "gross_amount",
        "net_amount",
        "cogs",
    } <= cols:
        return f'''```python
sem_layer = SemanticMetricLayer()
with StatefulWhatIfSession({primary_table}, dataset_id={primary_table!r}, semantic_layer=sem_layer) as wi_sess:
    wi_turn = wi_sess.ask({question!r}, scenario_name="what_if_turn_1")
ANALYSIS_METRICS = {{
    "baseline_net_profit": wi_turn.baseline_metrics["net_profit"],
    "scenario_net_profit": wi_turn.scenario_metrics["net_profit"],
    "delta_net_profit": wi_turn.deltas["net_profit"],
    "baseline_net_revenue": wi_turn.baseline_metrics["net_revenue"],
    "scenario_net_revenue": wi_turn.scenario_metrics["net_revenue"],
    "dropped_group_count": len(wi_turn.dropped_groups),
    "elasticity_volume_impact_pct": wi_turn.elasticity_volume_impact_pct,
    "profit_bridge_closure_ok": int(wi_turn.profit_bridge_closure_ok),
    "semantic_guardrail_violations": len(wi_turn.guardrail_violations),
}}
print(wi_turn.summary_markdown)
print("\\n=== Semantic Metric Layer (Before vs After) ===")
print("Before:", wi_turn.semantic_metrics_before)
print("After :", wi_turn.semantic_metrics_after)
print("\\n=== Profit Bridge Breakdown ===")
print(wi_turn.profit_bridge)
```'''

    if plan.industry_domain == "market_intel_rag" and {
        "ticker",
        "annual_revenue_bn",
        "roe_pct",
    } <= cols:
        return f'''```python
peer_ranked = duckdb_conn.execute("""
    SELECT
        ticker,
        company_archetype,
        store_count,
        annual_revenue_bn,
        gross_margin_pct,
        store_op_margin_pct,
        sssg_pct,
        roe_pct
    FROM {primary_table}
    ORDER BY roe_pct DESC
""").df()
intel_client = MarketIntelligenceClient()
citations = intel_client.search_web_intelligence(
    "现制咖啡下沉市场 自营门店经营利润率", max_results=2, allow_online=False
)
cite_audit = audit_citations_integrity(citations)
sizing = estimate_tam_sam_som(
    market_name="China Freshly-Made Coffee & Tea",
    total_target_population=1_400_000_000,
    annual_spend_per_capita=320.0,
    serviceable_segment_share=0.55,
    obtainable_market_share=0.14,
)
ANALYSIS_METRICS = {{
    "peer_count": int(len(peer_ranked)),
    "top_roe_peer": str(peer_ranked.iloc[0]["ticker"]),
    "top_roe_pct": round(float(peer_ranked.iloc[0]["roe_pct"]), 2),
    "median_store_op_margin_pct": round(float(peer_ranked["store_op_margin_pct"].median()), 2),
    "tam_rmb_bn": sizing.tam_value,
    "sam_rmb_bn": sizing.sam_value,
    "som_rmb_bn": sizing.som_value,
    "verified_citation_count": cite_audit.verified_anchor_count,
    "citation_audit_passed": int(cite_audit.audit_passed),
}}
print("=== Comparable Peer Financial Benchmark (Ranked by ROE) ===")
print(peer_ranked.to_string(index=False))
print(f"\\n=== Market Sizing (TAM/SAM/SOM) ===\\nTAM={{sizing.tam_value}}B -> SAM={{sizing.sam_value}}B -> SOM={{sizing.som_value}}B RMB")
print("\\n=== Anchored Hybrid RAG Citations ===")
for c in citations:
    print(f"{{c.citation_id}} {{c.source_locator}} (score={{c.relevance_score}}) | {{c.excerpt[:120]}}...")
```'''

    if plan.industry_domain == "finance_risk_rootcause" and {
        "baseline_revenue",
        "actual_revenue",
    } <= cols:
        return f'''```python
dim_candidates = [
    c for c in {primary_table}.columns
    if c not in {{"baseline_revenue", "actual_revenue", "is_iqr_outlier"}}
]
rca_rep = run_adtributor_root_cause(
    {primary_table},
    dim_cols=dim_candidates,
    baseline_col="baseline_revenue",
    actual_col="actual_revenue",
    top_n=6,
)
ANALYSIS_METRICS = {{
    "total_baseline": rca_rep.total_baseline,
    "total_actual": rca_rep.total_actual,
    "total_delta": rca_rep.total_delta,
    "total_delta_pct": rca_rep.total_delta_pct,
    "top_single_dimension": rca_rep.top_single_dimension,
    "top_single_slice": rca_rep.top_single_slice,
    "top_single_explanatory_power_pct": rca_rep.top_single_explanatory_power_pct,
    "top_interaction_culprit": rca_rep.top_interaction_culprit,
    "top_interaction_explanatory_power_pct": rca_rep.top_interaction_explanatory_power_pct,
}}
print("=== Adtributor Dimension Surprise (JSD) Ranking ===")
print(rca_rep.dimension_surprise_ranking.to_string(index=False))
print("\\n=== Top Root-Cause Anomaly Slices ===")
print(rca_rep.top_root_cause_slices.to_string(index=False))
print(
    f"\\n>>> Pinpointed 2-Way Culprit: {{rca_rep.top_interaction_culprit}} "
    f"(Explanatory Power={{rca_rep.top_interaction_explanatory_power_pct}}%)"
)
```'''

    if plan.industry_domain == "forecasting_ml_shap" and {
        "order_date",
        "daily_cups",
        "promo_discount_pct",
    } <= cols:
        return f'''```python
ts_rep = forecast_seasonal_time_series(
    {primary_table},
    date_col="order_date",
    target_col="daily_cups",
    horizon=14,
    seasonal_period=7,
    method="sarimax",
)
feat_cols = [
    c for c in ["day_of_week", "is_weekend", "is_holiday", "temperature_c", "rain_mm", "promo_discount_pct", "lag_7d_cups"]
    if c in {primary_table}.columns
]
lgb_rep = train_lightgbm_demand_with_shap(
    {primary_table},
    feature_cols=feat_cols,
    target_col="daily_cups",
    seed=42,
)
ANALYSIS_METRICS = {{
    "ts_model": ts_rep.model_name,
    "ts_backtest_mape_pct": ts_rep.backtest_mape_pct,
    "forecast_14d_total_cups": ts_rep.forecast_total,
    "forecast_14d_daily_mean": ts_rep.forecast_mean,
    "lgb_test_mape_pct": lgb_rep.test_mape_pct,
    "lgb_test_r2": lgb_rep.test_r2,
    "shap_top_positive_driver": lgb_rep.top_positive_driver,
    "shap_top_negative_driver": lgb_rep.top_negative_driver,
}}
print("=== 14-Day Seasonal Forecast (First 5 Days) ===")
print(ts_rep.forecast_table.head(5).to_string(index=False))
print("\\n=== LightGBM TreeSHAP Feature Driver Attribution ===")
print(lgb_rep.shap_driver_table.to_string(index=False))
```'''

    if plan.industry_domain == "forecasting_ml_shap" and "churned_30d" in cols:
        return f'''```python
feat_cols = [
    c for c in ["recency_days", "orders_90d", "avg_discount_rate", "complaint_tickets", "tenure_months"]
    if c in {primary_table}.columns
]
churn_rep = train_churn_prediction_with_shap(
    {primary_table},
    feature_cols=feat_cols,
    target_col="churned_30d",
    seed=42,
)
ANALYSIS_METRICS = {{
    "base_churn_rate_pct": churn_rep.base_churn_rate_pct,
    "test_roc_auc": churn_rep.test_roc_auc,
    "precision_at_top_20_pct": churn_rep.precision_at_top_20_pct,
    "high_risk_customer_count": churn_rep.high_risk_customer_count,
    "top_churn_risk_driver": churn_rep.top_churn_risk_driver,
}}
print("=== LightGBM Customer Churn TreeSHAP Drivers ===")
print(churn_rep.shap_driver_table.to_string(index=False))
```'''

    if plan.industry_domain == "causal_ab_experiment_did" and {
        "is_exposed_nearby",
        "is_post",
        "daily_cups",
    } <= cols:
        return f'''```python
did_rep = evaluate_store_cannibalization_did(
    {primary_table},
    treated_col="is_exposed_nearby",
    period_col="is_post",
    outcome_col="daily_cups",
    store_col="store_id",
)
ANALYSIS_METRICS = {{
    "treated_store_count": did_rep.treated_store_count,
    "control_store_count": did_rep.control_store_count,
    "naive_before_after_diff": did_rep.naive_before_after_diff,
    "did_causal_effect_cups": did_rep.did_causal_effect,
    "cannibalization_rate_pct": did_rep.cannibalization_rate_pct,
    "ols_p_value": did_rep.ols_p_value,
    "ci_95_low": did_rep.ci_95_low,
    "ci_95_high": did_rep.ci_95_high,
    "is_statistically_significant": int(did_rep.is_statistically_significant),
}}
print("=== Store Cannibalization DID (Difference-in-Differences) Result ===")
print(
    f"Treated Pre->Post: {{did_rep.treated_pre_mean}} -> {{did_rep.treated_post_mean}} | "
    f"Control Pre->Post: {{did_rep.control_pre_mean}} -> {{did_rep.control_post_mean}}\\n"
    f"Naive Diff={{did_rep.naive_before_after_diff}} cups/day | "
    f"True DID Causal Effect={{did_rep.did_causal_effect}} cups/day ({{did_rep.cannibalization_rate_pct}}%)\\n"
    f"HC1 SE={{did_rep.ols_std_error}} | p-value={{did_rep.ols_p_value}} | "
    f"95% CI=[{{did_rep.ci_95_low}}, {{did_rep.ci_95_high}}]"
)
```'''

    if plan.industry_domain == "causal_ab_experiment_did" and {
        "variant",
        "net_order_value",
    } <= cols:
        return f'''```python
ctrl_df = {primary_table}[{primary_table}["variant"] == "control"]
trt_df = {primary_table}[{primary_table}["variant"] == "treatment"]
cont_rep = run_ab_test_continuous(ctrl_df["net_order_value"], trt_df["net_order_value"], seed=42)
ANALYSIS_METRICS = {{
    "control_mean": cont_rep.control_mean,
    "treatment_mean": cont_rep.treatment_mean,
    "relative_lift_pct": cont_rep.relative_lift_pct,
    "selected_test": cont_rep.selected_test_name,
    "p_value": cont_rep.p_value,
    "observed_power": cont_rep.observed_power,
    "is_statistically_significant": int(cont_rep.is_statistically_significant),
}}
if "converted" in {primary_table}.columns:
    prop_rep = run_ab_test_proportion(
        control_conversions=int(ctrl_df["converted"].sum()),
        control_total=int(len(ctrl_df)),
        treatment_conversions=int(trt_df["converted"].sum()),
        treatment_total=int(len(trt_df)),
    )
    ANALYSIS_METRICS["conversion_lift_pct_pts"] = prop_rep.absolute_lift_pct_pts
    ANALYSIS_METRICS["conversion_p_value"] = prop_rep.p_value
print("=== Rigorous A/B Test Causal Summary ===")
print(
    f"Test Selected: {{cont_rep.selected_test_name}} (Shapiro={{cont_rep.shapiro_normality_passed}}, Levene={{cont_rep.levene_equal_variance_passed}})\\n"
    f"Control={{cont_rep.control_mean}} vs Treatment={{cont_rep.treatment_mean}} (Lift={{cont_rep.relative_lift_pct}}%, p={{cont_rep.p_value}}, Power={{cont_rep.observed_power}})\\n"
    f"Bootstrap 95% CI=[{{cont_rep.bootstrap_ci_95_low}}, {{cont_rep.bootstrap_ci_95_high}}]"
)
```'''

    if plan.industry_domain == "customer_lifecycle_growth" and {
        "member_id_sha256",
        "order_date",
        "net_amount",
    } <= cols:
        return f'''```python
cohort_rep = compute_cohort_retention_and_ltv(
    {primary_table},
    customer_col="member_id_sha256",
    date_col="order_date",
    revenue_col="net_amount",
)
rfm_rep = compute_rfm_segmentation(
    {primary_table},
    customer_col="member_id_sha256",
    date_col="order_date",
    revenue_col="net_amount",
    gross_col="gross_amount" if "gross_amount" in {primary_table}.columns else None,
)
pareto_rep = compute_pareto_gini_concentration(
    {primary_table},
    entity_col="member_id_sha256",
    value_col="net_amount",
)
gross_total = (
    round(float({primary_table}["gross_amount"].sum()), 2)
    if "gross_amount" in {primary_table}.columns
    else rfm_rep.total_net_revenue
)
ANALYSIS_METRICS = {{
    "cohort_count": cohort_rep.cohort_count,
    "total_unique_customers": cohort_rep.total_unique_customers,
    "avg_m1_retention_pct": cohort_rep.avg_period_1_retention_pct,
    "decay_rate_lambda": cohort_rep.decay_rate_lambda,
    "observed_m0_arpu": cohort_rep.observed_m0_arpu,
    "projected_12m_ltv": cohort_rep.projected_12m_ltv,
    "champion_revenue_share_pct": rfm_rep.champion_revenue_share_pct,
    "at_risk_high_value_count": rfm_rep.at_risk_high_value_count,
    "subsidy_sensitive_count": rfm_rep.subsidy_sensitive_count,
    "top_20_pct_revenue_share_pct": pareto_rep.top_20_pct_entity_value_share_pct,
    "gini_coefficient": pareto_rep.gini_coefficient,
    "concentration_risk_level": pareto_rep.concentration_risk_level,
    "gross_gmv": gross_total,
    "net_revenue": rfm_rep.total_net_revenue,
}}
print("=== Monthly Cohort Retention Matrix (%) ===")
print(cohort_rep.retention_matrix.astype(object).fillna("-").to_string())
print("\\n=== RFM Five-Segment Value Summary ===")
print(rfm_rep.segment_summary.to_string(index=False))
print(
    f"\\n=== Pareto & Gini Diagnostic ===\\n"
    f"Top 20% Share={{pareto_rep.top_20_pct_entity_value_share_pct}}% | "
    f"Entities for 80% Rev={{pareto_rep.entities_for_80_pct_value_share_pct}}% | "
    f"Gini={{pareto_rep.gini_coefficient}} | Risk={{pareto_rep.concentration_risk_level}}"
)
```'''

    if {"gross_gmv", "return_rate", "ad_spend", "cogs_ratio"} <= cols:
        return f'''```python
df_q = duckdb_conn.execute("""
    SELECT
        channel,
        gross_gmv,
        ROUND(gross_gmv * (1.0 - return_rate), 2) AS net_revenue,
        ad_spend,
        ROUND(gross_gmv / NULLIF(ad_spend, 0), 2) AS gross_roas,
        ROUND((gross_gmv * (1.0 - return_rate)) / NULLIF(ad_spend, 0), 2) AS net_roas,
        ROUND((gross_gmv * (1.0 - return_rate)) * (1.0 - cogs_ratio) - ad_spend, 2) AS net_profit
    FROM {primary_table}
    ORDER BY net_profit DESC
""").df()
total_gross = round(float(df_q["gross_gmv"].sum()), 2)
total_net = round(float(df_q["net_revenue"].sum()), 2)
total_spend = round(float(df_q["ad_spend"].sum()), 2)
total_profit = round(float(df_q["net_profit"].sum()), 2)
top_channel = str(df_q.iloc[0]["channel"])
ANALYSIS_METRICS = {{
    "evaluated_channels": int(len(df_q)),
    "gross_gmv": total_gross,
    "net_revenue": total_net,
    "total_ad_spend": total_spend,
    "overall_net_roas": round(total_net / total_spend, 2),
    "total_net_contribution_profit": total_profit,
    "top_profit_channel": top_channel,
}}
print(df_q.to_string(index=False))
```'''

    if {"gross_amount", "net_amount", "quantity", "region", "channel"} <= cols:
        return f'''```python
summary_df = duckdb_conn.execute("""
    SELECT
        region,
        COUNT(*) AS clean_order_count,
        SUM(quantity) AS total_units,
        ROUND(SUM(gross_amount), 2) AS gross_gmv,
        ROUND(SUM(net_amount), 2) AS net_revenue,
        ROUND(AVG(net_amount), 2) AS avg_order_net,
        SUM(CASE WHEN is_iqr_outlier THEN 1 ELSE 0 END) AS outlier_orders
    FROM {primary_table}
    GROUP BY region
    ORDER BY net_revenue DESC
""").df()

channel_df = duckdb_conn.execute("""
    SELECT
        channel,
        COUNT(*) AS orders,
        ROUND(SUM(net_amount), 2) AS net_revenue
    FROM {primary_table}
    GROUP BY channel
    ORDER BY net_revenue DESC
""").df()

gross_total = round(float(summary_df["gross_gmv"].sum()), 2)
net_total = round(float(summary_df["net_revenue"].sum()), 2)
discount_rate_pct = round((1.0 - net_total / gross_total) * 100.0, 2)
ANALYSIS_METRICS = {{
    "clean_verified_orders": int(summary_df["clean_order_count"].sum()),
    "total_units_sold": int(summary_df["total_units"].sum()),
    "gross_gmv": gross_total,
    "net_revenue": net_total,
    "effective_subsidy_rate_pct": discount_rate_pct,
    "top_revenue_region": str(summary_df.iloc[0]["region"]),
    "top_revenue_channel": str(channel_df.iloc[0]["channel"]),
    "flagged_iqr_group_orders": int(summary_df["outlier_orders"].sum()),
}}
print("=== Regional Net Revenue Attribution ===")
print(summary_df.to_string(index=False))
print("\\n=== Channel Mix Breakdown ===")
print(channel_df.to_string(index=False))
```'''

    # Generic cross-industry quantitative profiler via DuckDB + Pandas
    return f'''```python
df_target = {primary_table}
row_cnt = int(len(df_target))
num_cols = list(df_target.select_dtypes(include="number").columns)
ANALYSIS_METRICS = {{"verified_row_count": row_cnt, "numeric_column_count": len(num_cols)}}
for col_name in num_cols[:5]:
    ANALYSIS_METRICS[f"sum_{{col_name}}"] = round(float(df_target[col_name].sum()), 2)
    ANALYSIS_METRICS[f"mean_{{col_name}}"] = round(float(df_target[col_name].mean()), 2)
print(df_target.describe().round(2).to_string())
```'''


class CodeActBusinessAgent:
    """End-to-end Code-Act Business Analysis Multi-Agent Engine (v0.2.0)."""

    def __init__(
        self,
        settings: AgentSettings | None = None,
        prompt_registry: PromptRegistry | None = None,
        code_generator: CodeGeneratorFn | None = None,
    ) -> None:
        self.settings = settings or AgentSettings()
        self.prompts = (prompt_registry or PromptRegistry()).load_all()
        self._custom_code_generator = code_generator
        self._gemini_client: GeminiInteractionsClient | None = None
        if self.settings.gemini_api_key and self._custom_code_generator is None:
            self._gemini_client = GeminiInteractionsClient(self.settings)

    def _generate_analysis_code(
        self,
        *,
        question: str,
        plan: AnalysisPlan,
        schemas: dict[str, list[str]],
        error_feedback: str | None,
        attempt: int,
    ) -> str:
        if self._custom_code_generator is not None:
            raw = self._custom_code_generator(question, plan, schemas, error_feedback, attempt)
            return extract_python_code(raw)

        if self._gemini_client is not None:
            schema_desc = "\n".join(
                f"- Table `{t}` (also DuckDB view `{t}`): columns={cols}"
                for t, cols in schemas.items()
            )
            retry_block = ""
            if error_feedback:
                retry_block = (
                    f"\n[SELF-HEALING RETRY #{attempt}] Previous code failed with error:\n"
                    f"{error_feedback}\nFix the root cause and output corrected Python code.\n"
                )
            user_prompt = (
                f"Business Question: {question}\n"
                f"Detected Industry: {plan.industry_domain}\n"
                f"Available Clean DataFrames & DuckDB Views:\n{schema_desc}\n"
                "Requirements:\n"
                "1. Use `duckdb_conn.execute(...)` and/or Pandas on the pre-loaded table variables.\n"
                "2. Store all key numerical conclusions in a dict named `ANALYSIS_METRICS`.\n"
                "3. Print clear summary tables to stdout.\n"
                "4. Return ONLY a single ```python ... ``` block.\n"
                f"{retry_block}"
            )
            turn = self._gemini_client.interact(
                prompt=user_prompt,
                system_instruction=self.prompts["code_analyst"].system_instruction,
                model=self.settings.gemini_coder_model,
            )
            return extract_python_code(turn.output_text)

        raw_fallback = synthesize_deterministic_analysis_code(
            question, plan, schemas, error_feedback, attempt
        )
        return extract_python_code(raw_fallback)

    def _run_critic_audit(
        self,
        *,
        provenance_records: list[DataProvenanceRecord],
        hygiene_reports: dict[str, DataHygieneReport],
        code_attempts: list[CodeActAttemptRecord],
        computed_metrics: dict[str, Any],
    ) -> CriticAuditReport:
        checks_passed: list[str] = []
        issues: list[str] = []

        # 1. Input Zero-PII & Provenance verification
        zero_pii_ok = all(r.pii_scan_passed for r in provenance_records)
        if zero_pii_ok:
            checks_passed.append(
                f"输入数据血缘与 Zero-PII 扫描通过（共 {len(provenance_records)} 张表）"
            )
        else:
            issues.append("存在未通过 Zero-PII 隐私扫描的数据集")

        # 2. Output stdout & metrics Zero-PII leak check
        combined_text = "\n".join(a.stdout for a in code_attempts) + "\n" + repr(computed_metrics)
        for pii_name, pattern in PII_VALUE_PATTERNS:
            if pattern.search(combined_text):
                zero_pii_ok = False
                issues.append(f"输出内容检测到疑似未脱敏隐私模式: {pii_name}")

        if zero_pii_ok:
            checks_passed.append("沙箱输出与指标字典二次隐私扫描通过（0 敏感明文泄露）")

        # 3. Data hygiene row-accounting closure check
        hygiene_closed = all(h.accounting_closed for h in hygiene_reports.values())
        if hygiene_closed:
            checks_passed.append("数据清洗行数勾稽核验闭合（原始行数 - 剔除异常项 == 净有效行数）")
        else:
            issues.append("数据清洗前后行数勾稽不闭合")

        # 4. Sandbox execution & numerical validity check
        if not code_attempts or not code_attempts[-1].success:
            issues.append("沙箱代码执行未成功，严禁在无代码执行结果下生成定量结论")
        else:
            checks_passed.append(
                f"沙箱代码执行成功（共执行 {len(code_attempts)} 轮，耗时 {code_attempts[-1].elapsed_ms:.2f} ms）"
            )

        if not computed_metrics:
            issues.append("未产出结构化定量指标字典 ANALYSIS_METRICS")
        else:
            nan_keys = [
                k
                for k, v in computed_metrics.items()
                if isinstance(v, float) and (math.isnan(v) or math.isinf(v))
            ]
            if nan_keys:
                issues.append(f"定量指标包含非法 NaN/Inf 数值: {nan_keys}")
            else:
                checks_passed.append(
                    f"全部 {len(computed_metrics)} 项定量指标均为有限实测值（零 NaN/Inf）"
                )

        # 5. Domain revenue reconciliation check
        if "gross_gmv" in computed_metrics and "net_revenue" in computed_metrics:
            gross_val = float(computed_metrics["gross_gmv"])
            net_val = float(computed_metrics["net_revenue"])
            if gross_val + 1e-6 >= net_val:
                checks_passed.append(
                    f"商业营收口径勾稽通过（毛 GMV {gross_val:,.2f} >= 净实收 {net_val:,.2f}）"
                )
            else:
                hygiene_closed = False
                issues.append(f"净实收 ({net_val}) 异常大于毛 GMV ({gross_val})，口径矛盾")

        verdict = "AUDIT_PASSED" if not issues else "AUDIT_REJECTED"
        return CriticAuditReport(
            verdict=verdict,
            zero_pii_passed=zero_pii_ok,
            accounting_closed=hygiene_closed and not issues,
            metrics_verified=len(computed_metrics),
            checks_passed=checks_passed,
            issues=issues,
        )

    def _synthesize_markdown_report(
        self,
        *,
        plan: AnalysisPlan,
        provenance_records: list[DataProvenanceRecord],
        hygiene_reports: dict[str, DataHygieneReport],
        code_attempts: list[CodeActAttemptRecord],
        computed_metrics: dict[str, Any],
        audit_report: CriticAuditReport,
        used_self_healing: bool,
    ) -> str:
        lines: list[str] = [
            f"# 综合性商业分析诊断报告（行业域：`{plan.industry_domain}`）",
            "",
            f"> **分析命题**：{plan.question}  ",
            f"> **质检审计状态**：`{audit_report.verdict}` | **代码自愈触发**：`{'是' if used_self_healing else '否（一次通过）'}`",
            "",
            "## 一、 核心执行结论（Executive Summary）",
        ]
        for k, v in computed_metrics.items():
            val_str = f"{v:,.2f}" if isinstance(v, float) else str(v)
            lines.append(f"- **`{k}`**：`{val_str}`")

        lines.extend(["", "## 二、 MECE 分析假设树（Hypothesis Tree）"])
        for h in plan.hypotheses:
            lines.append(f"- {h}")

        lines.extend(
            [
                "",
                "## 三、 自动化数据体检与清洗对账明细（Data Hygiene Reconciliation）",
                "| 数据表标识 | 原始行数 | 重复主键剔除 | 关键缺失剔除 | 负值异常剔除 | 净有效行数 | 有效留存率 | IQR离群标记 | 勾稽闭合 |",
                "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for t_name, h_rep in hygiene_reports.items():
            closed_badge = "✅ 闭合" if h_rep.accounting_closed else "❌ 异常"
            lines.append(
                f"| `{t_name}` | {h_rep.raw_rows} | {h_rep.duplicate_pk_removed} | "
                f"{h_rep.null_critical_removed} | {h_rep.negative_anomalies_removed} | "
                f"**{h_rep.clean_rows}** | {h_rep.retention_rate_pct}% | "
                f"{h_rep.iqr_outliers_flagged} | {closed_badge} |"
            )

        if code_attempts and code_attempts[-1].stdout.strip():
            lines.extend(
                [
                    "",
                    "## 四、 沙箱 SQL/Python 实测归因结果表",
                    "```text",
                    code_attempts[-1].stdout.strip(),
                    "```",
                ]
            )

        lines.extend(["", "## 五、 Critic 独立审计与勾稽核验清单"])
        for chk in audit_report.checks_passed:
            lines.append(f"- ✅ {chk}")
        for iss in audit_report.issues:
            lines.append(f"- ❌ {iss}")

        lines.extend(
            [
                "",
                "## 六、 数据来源、规模、获取方式与 Zero-PII 合规声明",
                "| 数据集标识 | 行业场景 | 数据来源类别 | 规模 (行列 / 时间窗口 / 内存) | 获取方式 | PII 隐私扫描 |",
                "| :--- | :--- | :--- | :--- | :--- | :---: |",
            ]
        )
        for rec in provenance_records:
            pii_badge = "✅ 0 PII (PASS)" if rec.pii_scan_passed else "❌ BLOCKED"
            lines.append(
                f"| `{rec.dataset_id}` | {rec.industry_domain} | {rec.source_category} | "
                f"{rec.row_count}行×{rec.column_count}列 / {rec.time_span} / {rec.memory_bytes}B | "
                f"`{rec.acquisition_method}` | {pii_badge} |"
            )

        return "\n".join(lines)

    def analyze(
        self,
        *,
        question: str,
        tables: list[TableInputSpec],
    ) -> AgentPipelineResult:
        """Execute full 5-stage Code-Act analysis pipeline over one or more business tables."""
        if not tables:
            raise ValueError("At least one TableInputSpec is required for analysis.")

        provenance_records: list[DataProvenanceRecord] = []
        hygiene_reports: dict[str, DataHygieneReport] = {}
        schemas: dict[str, list[str]] = {}

        sandbox = StatefulCodeSandbox()
        # Pre-bind verified v0.3.0 + v0.4.0 analytics operators into sandbox namespace
        sandbox.namespace["compute_cohort_retention_and_ltv"] = compute_cohort_retention_and_ltv
        sandbox.namespace["compute_rfm_segmentation"] = compute_rfm_segmentation
        sandbox.namespace["compute_pareto_gini_concentration"] = compute_pareto_gini_concentration
        sandbox.namespace["run_ab_test_continuous"] = run_ab_test_continuous
        sandbox.namespace["run_ab_test_proportion"] = run_ab_test_proportion
        sandbox.namespace["compute_ab_sample_size_mde"] = compute_ab_sample_size_mde
        sandbox.namespace["compute_price_elasticity"] = compute_price_elasticity
        sandbox.namespace["evaluate_store_cannibalization_did"] = evaluate_store_cannibalization_did
        sandbox.namespace["forecast_seasonal_time_series"] = forecast_seasonal_time_series
        sandbox.namespace["train_lightgbm_demand_with_shap"] = train_lightgbm_demand_with_shap
        sandbox.namespace["train_churn_prediction_with_shap"] = train_churn_prediction_with_shap
        sandbox.namespace["analyze_three_statements_and_dupont"] = analyze_three_statements_and_dupont
        sandbox.namespace["run_monte_carlo_npv_irr"] = run_monte_carlo_npv_irr
        sandbox.namespace["run_adtributor_root_cause"] = run_adtributor_root_cause
        sandbox.namespace["HybridResearchKnowledgeBase"] = HybridResearchKnowledgeBase
        sandbox.namespace["MarketIntelligenceClient"] = MarketIntelligenceClient
        sandbox.namespace["estimate_tam_sam_som"] = estimate_tam_sam_som
        sandbox.namespace["audit_citations_integrity"] = audit_citations_integrity
        sandbox.namespace["SemanticMetricLayer"] = SemanticMetricLayer
        sandbox.namespace["StatefulWhatIfSession"] = StatefulWhatIfSession
        sandbox.namespace["WhatIfLeverSpec"] = WhatIfLeverSpec
        sandbox.namespace["parse_what_if_instruction"] = parse_what_if_instruction
        sandbox.namespace["simulate_what_if_dataframe"] = simulate_what_if_dataframe
        sandbox.namespace["run_anomaly_radar"] = run_anomaly_radar
        sandbox.namespace["generate_store_anomaly_radar_benchmark"] = generate_store_anomaly_radar_benchmark
        sandbox.namespace["SUPPORTED_CHART_TYPES"] = SUPPORTED_CHART_TYPES
        sandbox.namespace["recommend_chart_types"] = recommend_chart_types
        sandbox.namespace["auto_generate_executive_charts"] = auto_generate_executive_charts
        sandbox.namespace["build_waterfall_attribution_chart"] = build_waterfall_attribution_chart
        sandbox.namespace["build_conversion_funnel_chart"] = build_conversion_funnel_chart
        sandbox.namespace["build_cohort_retention_heatmap"] = build_cohort_retention_heatmap
        sandbox.namespace["build_rfm_bubble_quadrant_chart"] = build_rfm_bubble_quadrant_chart
        sandbox.namespace["build_dupont_treemap_chart"] = build_dupont_treemap_chart
        sandbox.namespace["build_forecast_confidence_band_chart"] = build_forecast_confidence_band_chart
        sandbox.namespace["build_monte_carlo_histogram_chart"] = build_monte_carlo_histogram_chart
        sandbox.namespace["build_shap_attribution_bar_chart"] = build_shap_attribution_bar_chart
        sandbox.namespace["build_sensitivity_tornado_chart"] = build_sensitivity_tornado_chart
        sandbox.namespace["build_store_competition_scatter_chart"] = build_store_competition_scatter_chart
        sandbox.namespace["ExportBundleRequest"] = ExportBundleRequest
        sandbox.namespace["build_demo_export_request"] = build_demo_export_request
        sandbox.namespace["export_interactive_html_dashboard"] = export_interactive_html_dashboard
        sandbox.namespace["export_publication_pdf_report"] = export_publication_pdf_report
        sandbox.namespace["export_executive_pptx_deck"] = export_executive_pptx_deck
        sandbox.namespace["export_formula_excel_workbook"] = export_formula_excel_workbook
        sandbox.namespace["export_all_four_deliverables"] = export_all_four_deliverables
        try:
            # Stage 0 & Stage 1a: Zero-PII ingestion + Automated Data Hygiene + DuckDB registration
            for spec in tables:
                raw_df, prov = load_compliant_business_table(
                    spec.source,
                    dataset_id=spec.table_name,
                    industry_domain=spec.industry_domain,
                    source_category=spec.source_category,
                    source_description=spec.source_description,
                    time_span=spec.time_span,
                    acquisition_method=spec.acquisition_method,
                )
                provenance_records.append(prov)

                clean_df, hygiene = profile_and_clean_dataset(
                    raw_df,
                    dataset_id=spec.table_name,
                    primary_key=spec.primary_key,
                    critical_not_null_cols=spec.critical_not_null_cols,
                    non_negative_cols=spec.non_negative_cols,
                    date_cols=spec.date_cols,
                    iqr_outlier_cols=spec.iqr_outlier_cols,
                )
                hygiene_reports[spec.table_name] = hygiene
                schemas[spec.table_name] = [str(c) for c in clean_df.columns]

                sandbox.namespace[f"{spec.table_name}_raw"] = raw_df
                sandbox.namespace[spec.table_name] = clean_df
                sandbox.duckdb_conn.register(spec.table_name, clean_df)

            # Stage 1b: Lead Planner / Orchestrator
            industry = classify_industry_domain(question, schemas)
            plan = AnalysisPlan(
                question=question,
                industry_domain=industry,
                hypotheses=build_default_mece_hypotheses(industry),
                target_tables=[t.table_name for t in tables],
            )

            # Stage 2: Code-Act Generation & Self-Healing Sandbox Execution Loop
            code_attempts: list[CodeActAttemptRecord] = []
            error_feedback: str | None = None

            for attempt_idx in range(1, self.settings.max_code_retries + 1):
                code = self._generate_analysis_code(
                    question=question,
                    plan=plan,
                    schemas=schemas,
                    error_feedback=error_feedback,
                    attempt=attempt_idx,
                )
                exec_res = sandbox.execute(code)
                tb_excerpt = (
                    exec_res.traceback_text[-600:] if exec_res.traceback_text else None
                )
                code_attempts.append(
                    CodeActAttemptRecord(
                        attempt=attempt_idx,
                        code=code,
                        success=exec_res.success,
                        stdout=exec_res.stdout,
                        error_type=exec_res.error_type,
                        traceback_excerpt=tb_excerpt,
                        elapsed_ms=exec_res.elapsed_ms,
                    )
                )

                if exec_res.success:
                    break

                # Never retry AST security violations — immediately terminate loop
                if exec_res.error_type == "SandboxSecurityError":
                    break

                error_feedback = (
                    f"ErrorType: {exec_res.error_type}\n"
                    f"Traceback:\n{tb_excerpt}\n"
                    f"Available Table Columns: {schemas}"
                )

            raw_metrics = sandbox.namespace.get("ANALYSIS_METRICS", {})
            computed_metrics = dict(raw_metrics) if isinstance(raw_metrics, dict) else {}
            used_self_healing = len(code_attempts) > 1 and code_attempts[-1].success

            # Stage 3: Critic & Privacy Auditor
            audit_report = self._run_critic_audit(
                provenance_records=provenance_records,
                hygiene_reports=hygiene_reports,
                code_attempts=code_attempts,
                computed_metrics=computed_metrics,
            )

            # Stage 4: Consulting Report Synthesizer
            report_md = self._synthesize_markdown_report(
                plan=plan,
                provenance_records=provenance_records,
                hygiene_reports=hygiene_reports,
                code_attempts=code_attempts,
                computed_metrics=computed_metrics,
                audit_report=audit_report,
                used_self_healing=used_self_healing,
            )

            return AgentPipelineResult(
                version="2.6.0",
                plan=plan,
                provenance_records=provenance_records,
                hygiene_reports=hygiene_reports,
                code_attempts=code_attempts,
                computed_metrics=computed_metrics,
                audit_report=audit_report,
                executive_report_markdown=report_md,
                used_self_healing=used_self_healing,
            )
        finally:
            sandbox.close()
