"""v0.3.0 Customer Lifecycle, Cohort Retention, LTV Decay, RFM & Pareto/Gini Test Suite (TC-LCY-017 .. TC-LCY-020)."""

import pandas as pd

from ba_agent import __version__ as BA_VERSION
from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.customer_lifecycle import (
    compute_cohort_retention_and_ltv,
    compute_pareto_gini_concentration,
    compute_rfm_segmentation,
    generate_customer_lifecycle_benchmark,
)


def test_tc_lcy_017_cohort_retention_and_ltv_decay() -> None:
    """TC-LCY-017: Verify 6 monthly cohorts, Period 0 == 100%, exponential decay & 12M LTV."""
    df_lcy, prov = generate_customer_lifecycle_benchmark(seed=42)
    assert prov.pii_scan_passed is True
    assert prov.row_count == len(df_lcy) and prov.row_count > 2000

    rep = compute_cohort_retention_and_ltv(df_lcy)
    assert rep.cohort_count == 6
    assert rep.total_unique_customers == 600
    assert rep.max_period_index == 5
    # Period 0 retention must always equal 100.0% for every cohort
    assert all(val == 100.0 for val in rep.retention_matrix[0].dropna().tolist())
    assert 0.0 < rep.avg_period_1_retention_pct < 100.0
    assert rep.avg_period_3_retention_pct is not None
    assert 0.0 < rep.avg_period_3_retention_pct <= rep.avg_period_1_retention_pct
    assert rep.decay_rate_lambda > 0.0
    assert rep.projected_12m_ltv > rep.observed_m0_arpu


def test_tc_lcy_018_rfm_five_segment_closure() -> None:
    """TC-LCY-018: Verify 5-tier RFM segmentation exact customer & revenue accounting closure."""
    df_lcy, _ = generate_customer_lifecycle_benchmark(seed=42)
    rep = compute_rfm_segmentation(df_lcy)

    assert rep.accounting_closed is True
    assert rep.total_customers == 600
    assert int(rep.segment_summary["customer_count"].sum()) == 600
    assert abs(float(rep.segment_summary["revenue_sum"].sum()) - rep.total_net_revenue) <= 0.05
    # Champions must contribute disproportionately more revenue share than headcount share
    assert rep.champion_revenue_share_pct > rep.champion_customer_share_pct
    assert rep.at_risk_high_value_count > 0
    assert rep.subsidy_sensitive_count > 0


def test_tc_lcy_019_pareto_lorenz_gini_concentration() -> None:
    """TC-LCY-019: Verify Pareto 80/20 & Gini exact bounds on skewed lifecycle data and uniform edge case."""
    df_lcy, _ = generate_customer_lifecycle_benchmark(seed=42)
    rep_skewed = compute_pareto_gini_concentration(
        df_lcy,
        entity_col="member_id_sha256",
        value_col="net_amount",
    )
    assert rep_skewed.total_entities == 600
    assert 0.35 < rep_skewed.gini_coefficient < 1.0
    assert rep_skewed.top_20_pct_entity_value_share_pct > 45.0
    assert 0.0 < rep_skewed.entities_for_80_pct_value_share_pct < 60.0

    # Exact uniform distribution edge case: Gini == 0.0, Top 20% share == 20.0%
    df_uniform = pd.DataFrame(
        {"sku_id": [f"SKU-{i:03d}" for i in range(1, 101)], "rev": [100.0] * 100}
    )
    rep_uni = compute_pareto_gini_concentration(df_uniform, entity_col="sku_id", value_col="rev")
    assert rep_uni.gini_coefficient == 0.0
    assert rep_uni.top_20_pct_entity_value_share_pct == 20.0
    assert rep_uni.entities_for_80_pct_value_share_pct == 80.0
    assert "LOW" in rep_uni.concentration_risk_level


def test_tc_lcy_020_code_act_lifecycle_end_to_end() -> None:
    """TC-LCY-020: End-to-end 5-stage Code-Act pipeline executing Cohort + RFM + Pareto diagnosis."""
    df_lcy, prov = generate_customer_lifecycle_benchmark(seed=42)
    agent = CodeActBusinessAgent()
    res = agent.analyze(
        question="请对会员消费流水进行同期群Cohort留存、12个月LTV预测、RFM五维分群及帕累托基尼集中度分析",
        tables=[
            TableInputSpec(
                table_name="member_orders",
                source=df_lcy,
                industry_domain=prov.industry_domain,
                source_category=prov.source_category,
                source_description=prov.source_description,
                time_span=prov.time_span,
                acquisition_method=prov.acquisition_method,
                primary_key="order_id",
                non_negative_cols=("gross_amount", "net_amount"),
                date_cols=("order_date",),
            )
        ],
    )
    assert res.version == BA_VERSION
    assert res.plan.industry_domain == "customer_lifecycle_growth"
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert res.computed_metrics["cohort_count"] == 6
    assert res.computed_metrics["total_unique_customers"] == 600
    assert res.computed_metrics["projected_12m_ltv"] > res.computed_metrics["observed_m0_arpu"]
    assert res.computed_metrics["gini_coefficient"] > 0.35
    assert "Monthly Cohort Retention Matrix" in res.executive_report_markdown
    assert "RFM Five-Segment Value Summary" in res.executive_report_markdown
