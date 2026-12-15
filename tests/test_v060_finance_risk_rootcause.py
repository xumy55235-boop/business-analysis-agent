"""v0.6.0 Three-Statement DuPont, Monte Carlo Risk & Adtributor Test Suite (TC-FIN-030 .. TC-RCA-034)."""

import pandas as pd

from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.finance_risk_rootcause import (
    analyze_three_statements_and_dupont,
    generate_root_cause_anomaly_benchmark,
    run_adtributor_root_cause,
    run_monte_carlo_npv_irr,
)


def test_tc_fin_030_three_statements_and_5factor_dupont() -> None:
    """TC-FIN-030: Verify 3-statement reconciliation, 5-factor DuPont ROE closure & imbalance detection."""
    # Balanced 3-statement corporate financial snapshot (in RMB millions)
    rep = analyze_three_statements_and_dupont(
        revenue=2400.0,
        cogs=1080.0,
        operating_expenses=840.0,
        interest_expense=30.0,
        tax_expense=112.5,
        net_income=337.5,
        total_assets=3000.0,
        total_liabilities=1200.0,
        shareholders_equity=1800.0,
        beginning_cash=400.0,
        cfo=420.0,
        cfi=-260.0,
        cff=-50.0,
        ending_cash=510.0,
    )
    assert rep.all_identities_reconciled is True
    assert rep.gross_margin_pct == 55.0
    assert rep.ebit_margin_pct == 20.0
    assert rep.roe_pct == 18.75
    assert rep.dupont_reconstructed_roe_pct == 18.75
    assert rep.dupont_closure_error_pct < 1e-4
    assert rep.cfo_to_net_income_ratio == 1.244

    # Detect unbalanced Balance Sheet immediately
    bad = analyze_three_statements_and_dupont(
        revenue=2400.0,
        cogs=1080.0,
        operating_expenses=840.0,
        interest_expense=30.0,
        tax_expense=112.5,
        net_income=337.5,
        total_assets=3000.0,
        total_liabilities=1000.0,  # Intentionally off by 200
        shareholders_equity=1800.0,
        beginning_cash=400.0,
        cfo=420.0,
        cfi=-260.0,
        cff=-50.0,
        ending_cash=510.0,
    )
    assert bad.balance_sheet_reconciled is False
    assert bad.all_identities_reconciled is False


def test_tc_rsk_031_monte_carlo_10000_npv_irr() -> None:
    """TC-RSK-031: Verify 10,000-trial vectorized Monte Carlo NPV/IRR & Spearman tornado ranking."""
    rep = run_monte_carlo_npv_irr(
        capex_mean=3_500_000.0,
        capex_std=350_000.0,
        year1_rev_mean=2_600_000.0,
        year1_rev_std=380_000.0,
        growth_mean=0.14,
        growth_std=0.06,
        fcf_margin_mean=0.22,
        fcf_margin_std=0.045,
        wacc_mean=0.10,
        wacc_std=0.012,
        n_simulations=10_000,
        seed=42,
    )
    assert rep.n_simulations == 10_000
    assert 0.0 < rep.prob_npv_positive_pct <= 100.0
    assert rep.p5_npv_var < rep.p50_npv < rep.p95_npv
    assert rep.p5_irr_pct < rep.mean_irr_pct < rep.p95_irr_pct
    assert len(rep.tornado_sensitivity_table) == 5
    assert abs(float(rep.tornado_sensitivity_table["variance_share_pct"].sum()) - 100.0) <= 0.1
    # Verify exact reproducibility with same seed
    rep2 = run_monte_carlo_npv_irr(
        capex_mean=3_500_000.0,
        capex_std=350_000.0,
        year1_rev_mean=2_600_000.0,
        year1_rev_std=380_000.0,
        growth_mean=0.14,
        growth_std=0.06,
        fcf_margin_mean=0.22,
        fcf_margin_std=0.045,
        wacc_mean=0.10,
        wacc_std=0.012,
        n_simulations=10_000,
        seed=42,
    )
    assert rep.mean_npv == rep2.mean_npv and rep.p5_npv_var == rep2.p5_npv_var


def test_tc_rca_032_adtributor_single_and_pair_drilldown() -> None:
    """TC-RCA-032: Pinpoint injected East × Delivery -58% drop inside 192-cell cube via Adtributor."""
    df_cube, prov = generate_root_cause_anomaly_benchmark(seed=42)
    assert prov.pii_scan_passed is True
    assert len(df_cube) == 192

    rep = run_adtributor_root_cause(
        df_cube,
        dim_cols=["region", "channel", "category", "store_tier"],
        baseline_col="baseline_revenue",
        actual_col="actual_revenue",
    )
    assert "DROP" in rep.anomaly_direction
    assert rep.total_delta < 0.0
    assert rep.top_single_dimension in {"region", "channel"}
    assert "East" in rep.top_interaction_culprit and "Delivery" in rep.top_interaction_culprit
    assert rep.top_interaction_explanatory_power_pct > 90.0


def test_tc_rca_033_adtributor_surge_detection() -> None:
    """TC-RCA-033: Verify Adtributor symmetrically pinpoints positive viral revenue surges."""
    df_surge = pd.DataFrame(
        [
            {"region": "North", "channel": "MiniApp", "baseline_revenue": 100000.0, "actual_revenue": 240000.0},
            {"region": "North", "channel": "DineIn", "baseline_revenue": 100000.0, "actual_revenue": 101000.0},
            {"region": "South", "channel": "MiniApp", "baseline_revenue": 100000.0, "actual_revenue": 99500.0},
            {"region": "South", "channel": "DineIn", "baseline_revenue": 100000.0, "actual_revenue": 100500.0},
        ]
    )
    rep = run_adtributor_root_cause(df_surge, dim_cols=["region", "channel"])
    assert "SURGE" in rep.anomaly_direction
    assert rep.total_delta == 141000.0
    assert "North" in rep.top_interaction_culprit and "MiniApp" in rep.top_interaction_culprit
    assert rep.top_interaction_explanatory_power_pct > 95.0


def test_tc_rca_034_code_act_rootcause_end_to_end() -> None:
    """TC-RCA-034: End-to-end 5-stage Code-Act pipeline running Adtributor multi-dim drill-down."""
    df_cube, prov = generate_root_cause_anomaly_benchmark(seed=42)
    agent = CodeActBusinessAgent()
    res = agent.analyze(
        question="使用Adtributor算法对本周多维营收异动进行根因自动下钻，定位最大拖累组合切片",
        tables=[
            TableInputSpec(
                table_name="anomaly_cube",
                source=df_cube,
                industry_domain=prov.industry_domain,
                source_category=prov.source_category,
                source_description=prov.source_description,
                time_span=prov.time_span,
                acquisition_method=prov.acquisition_method,
                non_negative_cols=("baseline_revenue", "actual_revenue"),
            )
        ],
    )
    assert res.plan.industry_domain == "finance_risk_rootcause"
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert "East" in str(res.computed_metrics["top_interaction_culprit"])
    assert "Delivery" in str(res.computed_metrics["top_interaction_culprit"])
    assert "Adtributor Dimension Surprise" in res.executive_report_markdown
