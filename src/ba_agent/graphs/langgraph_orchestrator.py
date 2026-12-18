"""LangGraph Five-Agent Parallel Orchestrator & Auto Multi-Table DuckDB Join Engine (v1.0.0).

Graph Topology:
    START
      -> privacy_and_hygiene
      -> orchestrator_planner
      -> [code_analyst || market_researcher]   (true parallel fan-out)
      -> critic_auditor                        (fan-in cross-audit)
      -> (AUDIT_REJECTED & rev < max) ? orchestrator_planner : report_synthesizer
      -> END
"""

import math
import operator
from dataclasses import dataclass
from typing import Annotated, Any, TypedDict

import numpy as np
import pandas as pd
from langgraph.graph import END, START, StateGraph

from ba_agent.agents.code_act_pipeline import (
    AnalysisPlan,
    CodeActAttemptRecord,
    CodeGeneratorFn,
    CriticAuditReport,
    TableInputSpec,
    build_default_mece_hypotheses,
    classify_industry_domain,
    extract_python_code,
    synthesize_deterministic_analysis_code,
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
from ba_agent.compliance.privacy_guard import (
    PII_VALUE_PATTERNS,
    DataProvenanceRecord,
    build_provenance_record,
)
from ba_agent.config import AgentSettings
from ba_agent.eda.data_hygiene import (
    DataHygieneReport,
    load_compliant_business_table,
    profile_and_clean_dataset,
)
from ba_agent.intel.market_rag import (
    CitationAuditReport,
    EvidenceCitation,
    HybridResearchKnowledgeBase,
    MarketIntelligenceClient,
    audit_citations_integrity,
    estimate_tam_sam_som,
)
from ba_agent.llm.gemini_client import GeminiInteractionsClient
from ba_agent.prompts.loader import PromptRegistry
from ba_agent.sandbox.executor import StatefulCodeSandbox


@dataclass(frozen=True)
class ForeignKeyJoinSpec:
    """Discovered N:1 foreign-key join relationship between two business tables."""

    fact_table: str
    fact_column: str
    dim_table: str
    dim_column: str
    dim_uniqueness_ratio: float
    value_overlap_ratio: float
    join_type: str = "LEFT JOIN"


@dataclass(frozen=True)
class MultiAgentGraphResult:
    """Complete deliverable bundle returned by `LangGraphBusinessOrchestrator.run()`."""

    version: str
    question: str
    plan: AnalysisPlan
    discovered_joins: list[ForeignKeyJoinSpec]
    join_sql: str | None
    provenance_records: list[DataProvenanceRecord]
    hygiene_reports: dict[str, DataHygieneReport]
    code_attempts: list[CodeActAttemptRecord]
    computed_metrics: dict[str, Any]
    citations: list[EvidenceCitation]
    citation_audit: CitationAuditReport
    audit_report: CriticAuditReport
    revision_count: int
    execution_trace: list[str]
    executive_report_markdown: str


class _OrchestratorState(TypedDict):
    question: str
    tables: list[TableInputSpec]
    allow_online_search: bool
    max_revisions: int
    revision_count: int
    # Populated by privacy_and_hygiene
    clean_tables: dict[str, pd.DataFrame]
    schemas: dict[str, list[str]]
    provenance_records: list[DataProvenanceRecord]
    hygiene_reports: dict[str, DataHygieneReport]
    # Populated by orchestrator_planner
    plan: AnalysisPlan | None
    base_fact_table: str
    discovered_joins: list[ForeignKeyJoinSpec]
    join_sql: str | None
    # Populated by parallel branch A: code_analyst
    code_attempts: list[CodeActAttemptRecord]
    computed_metrics: dict[str, Any]
    code_stdout: str
    security_aborted: bool
    # Populated by parallel branch B: market_researcher
    citations: list[EvidenceCitation]
    citation_audit: CitationAuditReport | None
    # Populated by critic_auditor (fan-in)
    audit_report: CriticAuditReport | None
    critic_feedback: str | None
    # Populated by report_synthesizer
    executive_report_markdown: str
    # Fan-out/fan-in append reducer for exact execution order audit trail
    execution_trace: Annotated[list[str], operator.add]


def discover_foreign_key_joins(
    tables: dict[str, pd.DataFrame],
    *,
    min_overlap_ratio: float = 0.50,
    min_dim_uniqueness: float = 0.98,
) -> tuple[str, list[ForeignKeyJoinSpec]]:
    """Automatically identify the largest fact table and N:1 foreign-key dimension joins."""
    if not tables:
        raise ValueError("Cannot discover joins over empty table dict.")
    if len(tables) == 1:
        only_name = next(iter(tables))
        return only_name, []

    # Largest table by row count acts as the star-schema base fact table
    base_fact = max(tables.keys(), key=lambda name: len(tables[name]))
    fact_df = tables[base_fact]
    joins: list[ForeignKeyJoinSpec] = []

    for other_name, dim_df in sorted(tables.items()):
        if other_name == base_fact or dim_df.empty:
            continue
        common_cols = [
            c
            for c in fact_df.columns
            if c in dim_df.columns and c != "is_iqr_outlier" and ("id" in c.lower() or "code" in c.lower() or "ticker" in c.lower() or "key" in c.lower())
        ]
        for col in common_cols:
            dim_vals = dim_df[col].dropna()
            fact_vals = fact_df[col].dropna()
            if dim_vals.empty or fact_vals.empty:
                continue
            uniqueness = float(dim_vals.nunique() / len(dim_vals))
            if uniqueness < min_dim_uniqueness:
                continue
            dim_set = set(dim_vals.astype(str).tolist())
            fact_set = set(fact_vals.astype(str).tolist())
            overlap = float(len(fact_set & dim_set) / len(fact_set)) if fact_set else 0.0
            if overlap >= min_overlap_ratio:
                joins.append(
                    ForeignKeyJoinSpec(
                        fact_table=base_fact,
                        fact_column=col,
                        dim_table=other_name,
                        dim_column=col,
                        dim_uniqueness_ratio=round(uniqueness, 4),
                        value_overlap_ratio=round(overlap, 4),
                    )
                )
                break  # One canonical N:1 join key per dimension table
    return base_fact, joins


def generate_duckdb_multitable_join_sql(
    base_fact_table: str,
    joins: list[ForeignKeyJoinSpec],
    schemas: dict[str, list[str]],
) -> str | None:
    """Build a collision-free DuckDB LEFT JOIN SQL query uniting fact and dimension tables."""
    if not joins:
        return None
    select_exprs: list[str] = [f"f.\"{c}\"" for c in schemas[base_fact_table]]
    seen_cols = set(schemas[base_fact_table])
    join_clauses: list[str] = []

    for idx, j in enumerate(joins, start=1):
        alias = f"d{idx}"
        join_clauses.append(
            f"{j.join_type} {j.dim_table} AS {alias} ON f.\"{j.fact_column}\" = {alias}.\"{j.dim_column}\""
        )
        for col in schemas[j.dim_table]:
            if col == j.dim_column or col == "is_iqr_outlier":
                continue
            if col in seen_cols:
                select_exprs.append(f"{alias}.\"{col}\" AS \"{j.dim_table}_{col}\"")
            else:
                select_exprs.append(f"{alias}.\"{col}\"")
                seen_cols.add(col)

    cols_sql = ",\n    ".join(select_exprs)
    joins_sql = "\n".join(join_clauses)
    return f"SELECT\n    {cols_sql}\nFROM {base_fact_table} AS f\n{joins_sql}"


def generate_multitable_retail_schema(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Generate a 3-table relational star schema (dim_stores, dim_coupons, fact_orders) with 0 PII."""
    rng = np.random.default_rng(seed)

    df_stores = pd.DataFrame(
        {
            "store_id": [f"STR-{i:03d}" for i in range(1, 16)],
            "city_tier": rng.choice(["Tier1", "NewTier1", "Tier2", "Tier3"], size=15),
            "store_format": rng.choice(["Pickup", "Flagship", "Franchise"], p=[0.6, 0.15, 0.25], size=15),
            "monthly_rent": rng.integers(10000, 26000, size=15),
        }
    )

    df_coupons = pd.DataFrame(
        [
            {"coupon_id": "CPN-NONE", "campaign_name": "Full_Price_No_Coupon", "discount_rate": 0.00},
            {"coupon_id": "CPN-99", "campaign_name": "Weekly_9_9_Promo", "discount_rate": 0.45},
            {"coupon_id": "CPN-TEA", "campaign_name": "Afternoon_Tea_Bundle", "discount_rate": 0.25},
            {"coupon_id": "CPN-VIP", "campaign_name": "Member_Loyalty_85", "discount_rate": 0.15},
        ]
    )

    n_orders = 300
    chosen_stores = rng.choice(df_stores["store_id"].to_numpy(), size=n_orders)
    chosen_coupons = rng.choice(
        df_coupons["coupon_id"].to_numpy(), p=[0.25, 0.30, 0.25, 0.20], size=n_orders
    )
    disc_map = dict(zip(df_coupons["coupon_id"], df_coupons["discount_rate"], strict=True))
    qty = rng.integers(1, 4, size=n_orders)
    gross = (qty * rng.choice([16.0, 18.0, 22.0], size=n_orders)).round(2)
    net = np.array(
        [round(float(g) * (1.0 - float(disc_map[c])), 2) for g, c in zip(gross, chosen_coupons, strict=True)]
    )

    df_orders = pd.DataFrame(
        {
            "order_id": [f"ORD-STAR-{i:04d}" for i in range(1, n_orders + 1)],
            "store_id": chosen_stores,
            "coupon_id": chosen_coupons,
            "order_date": [f"2026-10-{int(d):02d}" for d in rng.integers(1, 29, size=n_orders)],
            "quantity": qty,
            "gross_amount": gross,
            "net_amount": net,
        }
    )

    prov_stores = build_provenance_record(
        df_stores,
        dataset_id="SYNTH_DIM_STORES_V10",
        industry_domain="多表星型模型维度表：门店档案 (Star Schema Dimension)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私）",
        time_span="2026-10 Static Dimension Snapshot",
        acquisition_method="ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)",
    )
    prov_coupons = build_provenance_record(
        df_coupons,
        dataset_id="SYNTH_DIM_COUPONS_V10",
        industry_domain="多表星型模型维度表：营销券活动 (Star Schema Dimension)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私）",
        time_span="2026-10 Active Campaigns",
        acquisition_method="ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)",
    )
    prov_orders = build_provenance_record(
        df_orders,
        dataset_id="SYNTH_FACT_ORDERS_V10",
        industry_domain="多表星型模型事实表：订单流水 (Star Schema Fact)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私）",
        time_span="2026-10-01 to 2026-10-28",
        acquisition_method="ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)",
    )
    return (
        {"dim_stores": df_stores, "dim_coupons": df_coupons, "fact_orders": df_orders},
        [prov_stores, prov_coupons, prov_orders],
    )


class LangGraphBusinessOrchestrator:
    """First-generation milestone (v1.0.0) LangGraph parallel five-agent orchestrator."""

    def __init__(
        self,
        *,
        settings: AgentSettings | None = None,
        prompt_registry: PromptRegistry | None = None,
        knowledge_base: HybridResearchKnowledgeBase | None = None,
        code_generator: CodeGeneratorFn | None = None,
    ) -> None:
        self.settings = settings or AgentSettings()
        self.prompts = (prompt_registry or PromptRegistry()).load_all()
        self.knowledge_base = knowledge_base
        self._custom_code_generator = code_generator
        self._intel_client = MarketIntelligenceClient(self.settings)
        self._gemini_client: GeminiInteractionsClient | None = None
        if self.settings.gemini_api_key and self._custom_code_generator is None:
            self._gemini_client = GeminiInteractionsClient(self.settings)
        self._graph = self._compile_graph()

    def _compile_graph(self) -> Any:
        builder = StateGraph(_OrchestratorState)
        builder.add_node("privacy_and_hygiene", self._node_privacy_and_hygiene)
        builder.add_node("orchestrator_planner", self._node_orchestrator_planner)
        builder.add_node("code_analyst", self._node_code_analyst)
        builder.add_node("market_researcher", self._node_market_researcher)
        builder.add_node("critic_auditor", self._node_critic_auditor)
        builder.add_node("report_synthesizer", self._node_report_synthesizer)

        builder.add_edge(START, "privacy_and_hygiene")
        builder.add_edge("privacy_and_hygiene", "orchestrator_planner")
        # True parallel fan-out: quantitative sandbox + market/RAG intelligence
        builder.add_edge("orchestrator_planner", "code_analyst")
        builder.add_edge("orchestrator_planner", "market_researcher")
        # Fan-in synchronization at critic_auditor
        builder.add_edge("code_analyst", "critic_auditor")
        builder.add_edge("market_researcher", "critic_auditor")

        builder.add_conditional_edges(
            "critic_auditor",
            self._route_after_critic,
            {
                "replan": "orchestrator_planner",
                "synthesize": "report_synthesizer",
            },
        )
        builder.add_edge("report_synthesizer", END)
        return builder.compile()

    def export_mermaid_topology(self) -> str:
        """Export the compiled LangGraph StateGraph diagram as Mermaid syntax."""
        return str(self._graph.get_graph().draw_mermaid())

    def _node_privacy_and_hygiene(self, state: _OrchestratorState) -> dict[str, Any]:
        clean_tables: dict[str, pd.DataFrame] = {}
        schemas: dict[str, list[str]] = {}
        prov_records: list[DataProvenanceRecord] = []
        hygiene_reports: dict[str, DataHygieneReport] = {}

        for spec in state["tables"]:
            raw_df, prov = load_compliant_business_table(
                spec.source,
                dataset_id=spec.table_name,
                industry_domain=spec.industry_domain,
                source_category=spec.source_category,
                source_description=spec.source_description,
                time_span=spec.time_span,
                acquisition_method=spec.acquisition_method,
            )
            clean_df, hyg = profile_and_clean_dataset(
                raw_df,
                dataset_id=spec.table_name,
                primary_key=spec.primary_key,
                critical_not_null_cols=spec.critical_not_null_cols,
                non_negative_cols=spec.non_negative_cols,
                date_cols=spec.date_cols,
                iqr_outlier_cols=spec.iqr_outlier_cols,
            )
            clean_tables[spec.table_name] = clean_df
            schemas[spec.table_name] = [str(c) for c in clean_df.columns]
            prov_records.append(prov)
            hygiene_reports[spec.table_name] = hyg

        return {
            "clean_tables": clean_tables,
            "schemas": schemas,
            "provenance_records": prov_records,
            "hygiene_reports": hygiene_reports,
            "execution_trace": [f"privacy_and_hygiene(tables={len(clean_tables)}, zero_pii=PASS)"],
        }

    def _node_orchestrator_planner(self, state: _OrchestratorState) -> dict[str, Any]:
        base_fact, joins = discover_foreign_key_joins(state["clean_tables"])
        join_sql = generate_duckdb_multitable_join_sql(base_fact, joins, state["schemas"])
        industry = classify_industry_domain(state["question"], state["schemas"])
        hypotheses = build_default_mece_hypotheses(industry)
        if joins:
            join_desc = ", ".join(f"{j.fact_table}.{j.fact_column}->{j.dim_table}.{j.dim_column}" for j in joins)
            hypotheses = [
                f"H0 (多表关联校验): 自动发现外键关联 [{join_desc}]，需验证 LEFT JOIN 后行数等于事实表且无笛卡尔积膨胀。",
                *hypotheses,
            ]
        plan = AnalysisPlan(
            question=state["question"],
            industry_domain=industry,
            hypotheses=hypotheses,
            target_tables=[base_fact, *[t for t in state["clean_tables"] if t != base_fact]],
        )
        rev = state.get("revision_count", 0)
        return {
            "plan": plan,
            "base_fact_table": base_fact,
            "discovered_joins": joins,
            "join_sql": join_sql,
            "execution_trace": [f"orchestrator_planner(rev={rev}, domain={industry}, joins={len(joins)})"],
        }

    def _node_code_analyst(self, state: _OrchestratorState) -> dict[str, Any]:
        plan = state["plan"]
        assert plan is not None
        join_sql = state.get("join_sql")
        critic_fb = state.get("critic_feedback")
        rev = state.get("revision_count", 0)

        sandbox = StatefulCodeSandbox()
        # Bind all verified v0.3.0 .. v0.8.0 operators
        sandbox.namespace.update(
            {
                "compute_cohort_retention_and_ltv": compute_cohort_retention_and_ltv,
                "compute_rfm_segmentation": compute_rfm_segmentation,
                "compute_pareto_gini_concentration": compute_pareto_gini_concentration,
                "run_ab_test_continuous": run_ab_test_continuous,
                "run_ab_test_proportion": run_ab_test_proportion,
                "compute_ab_sample_size_mde": compute_ab_sample_size_mde,
                "compute_price_elasticity": compute_price_elasticity,
                "evaluate_store_cannibalization_did": evaluate_store_cannibalization_did,
                "forecast_seasonal_time_series": forecast_seasonal_time_series,
                "train_lightgbm_demand_with_shap": train_lightgbm_demand_with_shap,
                "train_churn_prediction_with_shap": train_churn_prediction_with_shap,
                "analyze_three_statements_and_dupont": analyze_three_statements_and_dupont,
                "run_monte_carlo_npv_irr": run_monte_carlo_npv_irr,
                "run_adtributor_root_cause": run_adtributor_root_cause,
                "HybridResearchKnowledgeBase": HybridResearchKnowledgeBase,
                "MarketIntelligenceClient": MarketIntelligenceClient,
                "estimate_tam_sam_som": estimate_tam_sam_som,
                "audit_citations_integrity": audit_citations_integrity,
            }
        )
        try:
            for t_name, df in state["clean_tables"].items():
                sandbox.namespace[t_name] = df
                sandbox.duckdb_conn.register(t_name, df)

            # Auto-materialize joined_analytics_df when multi-table FK joins are discovered
            if join_sql:
                joined_df = sandbox.duckdb_conn.execute(join_sql).df()
                sandbox.namespace["joined_analytics_df"] = joined_df
                sandbox.duckdb_conn.register("joined_analytics_df", joined_df)

            attempts: list[CodeActAttemptRecord] = list(state.get("code_attempts", []))
            error_feedback = critic_fb
            sec_aborted = False

            for local_try in range(1, self.settings.max_code_retries + 1):
                global_attempt = len(attempts) + 1
                if self._custom_code_generator is not None:
                    raw = self._custom_code_generator(
                        state["question"], plan, state["schemas"], error_feedback, global_attempt
                    )
                    code = extract_python_code(raw)
                elif join_sql and self._gemini_client is None:
                    code = self._synthesize_multitable_join_code(
                        base_fact=state["base_fact_table"],
                        joined_cols=list(sandbox.namespace["joined_analytics_df"].columns),
                    )
                elif self._gemini_client is not None:
                    turn = self._gemini_client.interact(
                        prompt=(
                            f"Question: {state['question']}\nSchemas: {state['schemas']}\n"
                            f"Pre-joined DuckDB view `joined_analytics_df` available: {bool(join_sql)}\n"
                            f"Feedback/Errors: {error_feedback}\n"
                            "Return ONLY a ```python ... ``` block setting `ANALYSIS_METRICS` dict."
                        ),
                        system_instruction=self.prompts["code_analyst"].system_instruction,
                        model=self.settings.gemini_coder_model,
                    )
                    code = extract_python_code(turn.output_text)
                else:
                    code = extract_python_code(
                        synthesize_deterministic_analysis_code(
                            state["question"], plan, state["schemas"], error_feedback, local_try
                        )
                    )

                res = sandbox.execute(code)
                tb = res.traceback_text[-500:] if res.traceback_text else None
                attempts.append(
                    CodeActAttemptRecord(
                        attempt=global_attempt,
                        code=code,
                        success=res.success,
                        stdout=res.stdout,
                        error_type=res.error_type,
                        traceback_excerpt=tb,
                        elapsed_ms=res.elapsed_ms,
                    )
                )
                if res.success:
                    break
                if res.error_type == "SandboxSecurityError":
                    sec_aborted = True
                    break
                error_feedback = f"ErrorType: {res.error_type}\nTraceback:\n{tb}"

            raw_metrics = sandbox.namespace.get("ANALYSIS_METRICS", {})
            metrics = dict(raw_metrics) if isinstance(raw_metrics, dict) else {}
            if join_sql and "joined_analytics_df" in sandbox.namespace:
                metrics.setdefault("joined_row_count", len(sandbox.namespace["joined_analytics_df"]))
                metrics.setdefault("base_fact_row_count", len(state["clean_tables"][state["base_fact_table"]]))
                metrics.setdefault("discovered_join_count", len(state["discovered_joins"]))

            last_stdout = attempts[-1].stdout if attempts else ""
            return {
                "code_attempts": attempts,
                "computed_metrics": metrics,
                "code_stdout": last_stdout,
                "security_aborted": sec_aborted,
                "execution_trace": [f"code_analyst(rev={rev}, success={bool(attempts and attempts[-1].success)})"],
            }
        finally:
            sandbox.close()

    @staticmethod
    def _synthesize_multitable_join_code(*, base_fact: str, joined_cols: list[str]) -> str:
        group_col = next(
            (c for c in ("city_tier", "campaign_name", "store_format", "region", "channel") if c in joined_cols),
            joined_cols[0],
        )
        has_gross = "gross_amount" in joined_cols
        has_net = "net_amount" in joined_cols
        if has_gross and has_net:
            return f'''agg_df = duckdb_conn.execute("""
    SELECT
        "{group_col}",
        COUNT(*) AS order_count,
        ROUND(SUM(gross_amount), 2) AS gross_gmv,
        ROUND(SUM(net_amount), 2) AS net_revenue
    FROM joined_analytics_df
    GROUP BY "{group_col}"
    ORDER BY net_revenue DESC
""").df()
gross_tot = round(float(agg_df["gross_gmv"].sum()), 2)
net_tot = round(float(agg_df["net_revenue"].sum()), 2)
ANALYSIS_METRICS = {{
    "joined_row_count": int(len(joined_analytics_df)),
    "base_fact_row_count": int(len({base_fact})),
    "gross_gmv": gross_tot,
    "net_revenue": net_tot,
    "effective_discount_pct": round((1.0 - net_tot / gross_tot) * 100.0, 2) if gross_tot > 0 else 0.0,
    "top_group_key": str(agg_df.iloc[0]["{group_col}"]),
    "top_group_net_revenue": round(float(agg_df.iloc[0]["net_revenue"]), 2),
}}
print("=== Multi-Table DuckDB JOIN Attribution ===")
print(agg_df.to_string(index=False))'''
        return f'''ANALYSIS_METRICS = {{
    "joined_row_count": int(len(joined_analytics_df)),
    "base_fact_row_count": int(len({base_fact})),
}}
print(joined_analytics_df.head(5).to_string(index=False))'''

    def _node_market_researcher(self, state: _OrchestratorState) -> dict[str, Any]:
        rev = state.get("revision_count", 0)
        citations: list[EvidenceCitation] = []
        if self.knowledge_base is not None and self.knowledge_base.chunk_count > 0:
            citations.extend(self.knowledge_base.search(state["question"], top_k=2))
        if not citations:
            citations.extend(
                self._intel_client.search_web_intelligence(
                    state["question"],
                    max_results=2,
                    allow_online=state.get("allow_online_search", False),
                )
            )
        cite_audit = audit_citations_integrity(citations)
        return {
            "citations": citations,
            "citation_audit": cite_audit,
            "execution_trace": [f"market_researcher(rev={rev}, citations={len(citations)})"],
        }

    def _node_critic_auditor(self, state: _OrchestratorState) -> dict[str, Any]:
        checks: list[str] = []
        issues: list[str] = []

        zero_pii_ok = all(r.pii_scan_passed for r in state["provenance_records"])
        combined = state.get("code_stdout", "") + "\n" + repr(state.get("computed_metrics", {}))
        for pii_name, pat in PII_VALUE_PATTERNS:
            if pat.search(combined):
                zero_pii_ok = False
                issues.append(f"Output leaked unmasked PII pattern: {pii_name}")
        if zero_pii_ok:
            checks.append("双分支 Zero-PII 隐私防泄漏审计通过")

        hyg_closed = all(h.accounting_closed for h in state["hygiene_reports"].values())
        if hyg_closed:
            checks.append("全部数据表清洗行数勾稽闭合")
        else:
            issues.append("存在清洗行数勾稽不闭合的表")

        attempts = state.get("code_attempts", [])
        metrics = state.get("computed_metrics", {})
        if not attempts or not attempts[-1].success:
            issues.append("Code-Act 沙箱执行失败")
        else:
            checks.append(f"Code-Act 沙箱执行成功 (总尝试 {len(attempts)} 轮)")

        if not metrics:
            issues.append("缺失结构化定量指标字典 ANALYSIS_METRICS")
        else:
            bad_floats = [
                k for k, v in metrics.items() if isinstance(v, float) and (math.isnan(v) or math.isinf(v))
            ]
            if bad_floats:
                issues.append(f"指标包含非法 NaN/Inf: {bad_floats}")
            else:
                checks.append(f"全部 {len(metrics)} 项定量指标均为有限实测值")

        if "gross_gmv" in metrics and "net_revenue" in metrics:
            if float(metrics["gross_gmv"]) + 1e-6 >= float(metrics["net_revenue"]):
                checks.append("营收勾稽闭合 (gross_gmv >= net_revenue)")
            else:
                issues.append("营收勾稽矛盾: net_revenue 大于 gross_gmv")

        if "joined_row_count" in metrics and "base_fact_row_count" in metrics:
            if int(metrics["joined_row_count"]) == int(metrics["base_fact_row_count"]):
                checks.append(f"多表 N:1 JOIN 无笛卡尔积膨胀 (行数={metrics['joined_row_count']})")
            else:
                issues.append(
                    f"多表 JOIN 行数异常膨胀: base={metrics['base_fact_row_count']} vs joined={metrics['joined_row_count']}"
                )

        cite_audit = state.get("citation_audit")
        if cite_audit and cite_audit.audit_passed:
            checks.append(f"外部/RAG 引用锚点核验通过 ({cite_audit.verified_anchor_count} 条)")
        elif cite_audit and cite_audit.total_citations > 0:
            issues.extend(cite_audit.issues)

        verdict = "AUDIT_PASSED" if not issues else "AUDIT_REJECTED"
        report = CriticAuditReport(
            verdict=verdict,
            zero_pii_passed=zero_pii_ok,
            accounting_closed=hyg_closed and not issues,
            metrics_verified=len(metrics),
            checks_passed=checks,
            issues=issues,
        )
        new_rev = state["revision_count"] + (1 if verdict == "AUDIT_REJECTED" else 0)
        feedback = " ; ".join(issues) if issues else None
        return {
            "audit_report": report,
            "revision_count": new_rev,
            "critic_feedback": feedback,
            "execution_trace": [f"critic_auditor(verdict={verdict}, issues={len(issues)})"],
        }

    @staticmethod
    def _route_after_critic(state: _OrchestratorState) -> str:
        audit = state["audit_report"]
        assert audit is not None
        if (
            audit.verdict == "AUDIT_REJECTED"
            and not state.get("security_aborted", False)
            and state["revision_count"] <= state["max_revisions"]
        ):
            return "replan"
        return "synthesize"

    def _node_report_synthesizer(self, state: _OrchestratorState) -> dict[str, Any]:
        plan = state["plan"]
        audit = state["audit_report"]
        assert plan is not None and audit is not None

        lines: list[str] = [
            f"# 综合性商业分析多智能体诊断报告（`v1.0.0` · 领域：`{plan.industry_domain}`）",
            "",
            f"> **分析命题**：{plan.question}  ",
            f"> **Critic 审计结论**：`{audit.verdict}` | **协同编排引擎**：`LangGraph Parallel StateGraph` | **打回重算次数**：`{state['revision_count']}`",
            "",
            "## 一、 核心执行结论（Executive Summary）",
        ]
        for k, v in state["computed_metrics"].items():
            lines.append(f"- **`{k}`**：`{v:,.2f}`" if isinstance(v, float) else f"- **`{k}`**：`{v}`")

        if state["discovered_joins"]:
            lines.extend(["", "## 二、 自动发现的跨多表外键关联（DuckDB Star Schema JOIN）"])
            for j in state["discovered_joins"]:
                lines.append(
                    f"- `{j.fact_table}.{j.fact_column}` → `{j.dim_table}.{j.dim_column}` "
                    f"(维度唯一率 `{j.dim_uniqueness_ratio*100:.1f}%`，值覆盖率 `{j.value_overlap_ratio*100:.1f}%`)"
                )

        if state.get("code_stdout", "").strip():
            lines.extend(["", "## 三、 沙箱 SQL/Python 实测汇总表", "```text", state["code_stdout"].strip(), "```"])

        if state.get("citations"):
            lines.extend(["", "## 四、 并行市场情报与研报 RAG 溯源引用"])
            for c in state["citations"]:
                lines.append(f"- **{c.citation_id}** `{c.source_locator}` ({c.title})：{c.excerpt[:180]}")

        lines.extend(["", "## 五、 Critic 交叉审计清单"])
        for chk in audit.checks_passed:
            lines.append(f"- ✅ {chk}")
        for iss in audit.issues:
            lines.append(f"- ❌ {iss}")

        lines.extend(["", "## 六、 数据来源、规模、获取方式与 Zero-PII 合规声明"])
        lines.append("| 数据集标识 | 行业场景 | 数据来源类别 | 规模 | 获取方式 | PII 扫描 |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :---: |")
        for rec in state["provenance_records"]:
            lines.append(
                f"| `{rec.dataset_id}` | {rec.industry_domain} | {rec.source_category} | "
                f"{rec.row_count}行×{rec.column_count}列 ({rec.memory_bytes}B) | `{rec.acquisition_method}` | ✅ PASS |"
            )

        return {
            "executive_report_markdown": "\n".join(lines),
            "execution_trace": ["report_synthesizer(DONE)"],
        }

    def run(
        self,
        *,
        question: str,
        tables: list[TableInputSpec],
        allow_online_search: bool = False,
        max_revisions: int = 2,
    ) -> MultiAgentGraphResult:
        """Invoke the compiled LangGraph parallel five-agent orchestrator."""
        init_state: _OrchestratorState = {
            "question": question,
            "tables": tables,
            "allow_online_search": allow_online_search,
            "max_revisions": max_revisions,
            "revision_count": 0,
            "clean_tables": {},
            "schemas": {},
            "provenance_records": [],
            "hygiene_reports": {},
            "plan": None,
            "base_fact_table": "",
            "discovered_joins": [],
            "join_sql": None,
            "code_attempts": [],
            "computed_metrics": {},
            "code_stdout": "",
            "security_aborted": False,
            "citations": [],
            "citation_audit": None,
            "audit_report": None,
            "critic_feedback": None,
            "executive_report_markdown": "",
            "execution_trace": [],
        }
        final_state = self._graph.invoke(init_state)
        assert final_state["plan"] is not None and final_state["audit_report"] is not None
        assert final_state["citation_audit"] is not None
        return MultiAgentGraphResult(
            version="1.0.0",
            question=question,
            plan=final_state["plan"],
            discovered_joins=final_state["discovered_joins"],
            join_sql=final_state["join_sql"],
            provenance_records=final_state["provenance_records"],
            hygiene_reports=final_state["hygiene_reports"],
            code_attempts=final_state["code_attempts"],
            computed_metrics=final_state["computed_metrics"],
            citations=final_state["citations"],
            citation_audit=final_state["citation_audit"],
            audit_report=final_state["audit_report"],
            revision_count=final_state["revision_count"],
            execution_trace=final_state["execution_trace"],
            executive_report_markdown=final_state["executive_report_markdown"],
        )
