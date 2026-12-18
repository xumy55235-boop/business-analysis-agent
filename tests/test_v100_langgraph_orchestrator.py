"""v1.0.0 LangGraph Parallel Orchestrator & Auto Multi-Table Join Test Suite (TC-LG-039 .. TC-LG-043)."""

import pandas as pd
import pytest

from ba_agent import __version__
from ba_agent.agents.code_act_pipeline import AnalysisPlan, TableInputSpec
from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.graphs.langgraph_orchestrator import (
    LangGraphBusinessOrchestrator,
    discover_foreign_key_joins,
    generate_duckdb_multitable_join_sql,
    generate_multitable_retail_schema,
)
from ba_agent.intel.market_rag import HybridResearchKnowledgeBase


def _make_star_schema_specs() -> list[TableInputSpec]:
    tables, provs = generate_multitable_retail_schema(seed=42)
    return [
        TableInputSpec(
            table_name="dim_stores",
            source=tables["dim_stores"],
            industry_domain=provs[0].industry_domain,
            source_category=provs[0].source_category,
            source_description=provs[0].source_description,
            time_span=provs[0].time_span,
            acquisition_method=provs[0].acquisition_method,
            primary_key="store_id",
            non_negative_cols=("monthly_rent",),
        ),
        TableInputSpec(
            table_name="dim_coupons",
            source=tables["dim_coupons"],
            industry_domain=provs[1].industry_domain,
            source_category=provs[1].source_category,
            source_description=provs[1].source_description,
            time_span=provs[1].time_span,
            acquisition_method=provs[1].acquisition_method,
            primary_key="coupon_id",
            non_negative_cols=("discount_rate",),
        ),
        TableInputSpec(
            table_name="fact_orders",
            source=tables["fact_orders"],
            industry_domain=provs[2].industry_domain,
            source_category=provs[2].source_category,
            source_description=provs[2].source_description,
            time_span=provs[2].time_span,
            acquisition_method=provs[2].acquisition_method,
            primary_key="order_id",
            non_negative_cols=("quantity", "gross_amount", "net_amount"),
            date_cols=("order_date",),
        ),
    ]


def test_tc_lg_039_auto_foreign_key_discovery_and_join_sql() -> None:
    """TC-LG-039: Discover store_id & coupon_id N:1 joins automatically across 3-table schema."""
    tables, provs = generate_multitable_retail_schema(seed=42)
    assert all(p.pii_scan_passed for p in provs)

    base_fact, joins = discover_foreign_key_joins(tables)
    assert base_fact == "fact_orders"
    assert len(joins) == 2
    join_pairs = {(j.fact_column, j.dim_table) for j in joins}
    assert join_pairs == {("store_id", "dim_stores"), ("coupon_id", "dim_coupons")}

    schemas = {k: list(v.columns) for k, v in tables.items()}
    sql = generate_duckdb_multitable_join_sql(base_fact, joins, schemas)
    assert sql is not None
    assert "LEFT JOIN dim_stores" in sql and "LEFT JOIN dim_coupons" in sql


def test_tc_lg_040_langgraph_parallel_fanout_and_mermaid() -> None:
    """TC-LG-040: Verify LangGraph StateGraph parallel fan-out trace and Mermaid topology export."""
    orch = LangGraphBusinessOrchestrator()
    mermaid = orch.export_mermaid_topology()
    assert "orchestrator_planner" in mermaid
    assert "code_analyst" in mermaid
    assert "market_researcher" in mermaid
    assert "critic_auditor" in mermaid

    res = orch.run(
        question="联合门店表、优惠券表与订单表，分析各城市线级净实收贡献并检索现制咖啡下沉市场研报",
        tables=_make_star_schema_specs(),
    )
    assert res.version == __version__
    assert res.audit_report.verdict == "AUDIT_PASSED"
    trace_joined = " | ".join(res.execution_trace)
    assert "privacy_and_hygiene(" in trace_joined
    assert "code_analyst(" in trace_joined
    assert "market_researcher(" in trace_joined
    assert "critic_auditor(verdict=AUDIT_PASSED" in trace_joined
    assert "report_synthesizer(DONE)" in trace_joined


def test_tc_lg_041_multitable_3way_duckdb_join_no_fanout() -> None:
    """TC-LG-041: Verify 3-table DuckDB JOIN produces exact 300 rows (zero Cartesian fan-out)."""
    orch = LangGraphBusinessOrchestrator()
    res = orch.run(
        question="跨三表关联分析各城市线级订单净实收与有效折扣率",
        tables=_make_star_schema_specs(),
    )
    assert len(res.discovered_joins) == 2
    assert res.computed_metrics["joined_row_count"] == 300
    assert res.computed_metrics["base_fact_row_count"] == 300
    assert res.computed_metrics["gross_gmv"] > res.computed_metrics["net_revenue"]
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert "Multi-Table DuckDB JOIN Attribution" in res.executive_report_markdown


def test_tc_lg_042_critic_reject_triggers_replan_loop() -> None:
    """TC-LG-042: Critic rejects contradictory revenue (net > gross) and routes back for Revision 1."""
    call_counter = {"n": 0}

    def contradictory_then_fixed_coder(
        question: str,
        plan: AnalysisPlan,
        schemas: dict[str, list[str]],
        feedback: str | None,
        attempt: int,
    ) -> str:
        _ = (question, plan, schemas, attempt)
        call_counter["n"] += 1
        if call_counter["n"] == 1:
            # Deliberate accounting contradiction: net_revenue > gross_gmv
            return (
                "```python\n"
                "ANALYSIS_METRICS = {'gross_gmv': 1000.0, 'net_revenue': 1500.0}\n"
                "print('Bad revenue accounting')\n"
                "```"
            )
        # Revision 1 reads Critic feedback and repairs accounting
        assert feedback is not None and "营收勾稽矛盾" in feedback
        return (
            "```python\n"
            "g = round(float(fact_orders['gross_amount'].sum()), 2)\n"
            "n = round(float(fact_orders['net_amount'].sum()), 2)\n"
            "ANALYSIS_METRICS = {'gross_gmv': g, 'net_revenue': n, 'orders': int(len(fact_orders))}\n"
            "print(f'Fixed accounting: gross={g}, net={n}')\n"
            "```"
        )

    orch = LangGraphBusinessOrchestrator(code_generator=contradictory_then_fixed_coder)
    res = orch.run(
        question="核验三表关联营收勾稽闭环",
        tables=_make_star_schema_specs(),
        max_revisions=2,
    )
    assert res.revision_count == 1
    assert call_counter["n"] == 2
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert any("AUDIT_REJECTED" in t for t in res.execution_trace)
    assert any("AUDIT_PASSED" in t for t in res.execution_trace)


def test_tc_lg_043_langgraph_pii_hard_abort_and_custom_rag() -> None:
    """TC-LG-043: Hard-abort on unmasked PII in LangGraph node & inject custom Hybrid RAG KB."""
    kb = HybridResearchKnowledgeBase()
    kb.ingest_text(
        title="2026 Internal Strategy Memo",
        text="旗舰店型在Tier1城市虽然租金较高，但品牌溢价带动高毛利单品占比提升12个百分点。",
        source_name="strategy_memo_v10.md",
        period="2026-Q4",
    )
    orch = LangGraphBusinessOrchestrator(knowledge_base=kb)
    res = orch.run(
        question="旗舰店型在Tier1城市的品牌溢价与三表订单净实收表现如何",
        tables=_make_star_schema_specs(),
    )
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert any("strategy_memo_v10.md#chunk-1" in c.source_locator for c in res.citations)
    assert "strategy_memo_v10.md#chunk-1" in res.executive_report_markdown

    # PII hard abort inside LangGraph entry node
    dirty_spec = TableInputSpec(
        table_name="leaked_orders",
        source=pd.DataFrame({"order_id": ["1"], "customer_phone": ["13900001111"], "net": [20.0]}),
        industry_domain="Retail",
        source_category="Invalid",
        source_description="PII abort check",
        time_span="2026",
        acquisition_method="pytest negative test",
    )
    with pytest.raises(PIIComplianceError, match="ZERO-PII REDLINE BLOCKED"):
        orch.run(question="测试隐私阻断", tables=[dirty_spec])
