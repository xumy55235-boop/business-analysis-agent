"""v0.4.0 Causal Inference, A/B Test, Price Elasticity & Store DID Test Suite (TC-CAU-021 .. TC-CAU-025)."""

import numpy as np

from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.causal_inference import (
    compute_ab_sample_size_mde,
    compute_price_elasticity,
    evaluate_store_cannibalization_did,
    generate_causal_ab_and_did_benchmarks,
    run_ab_test_continuous,
    run_ab_test_proportion,
)


def test_tc_cau_021_ab_continuous_assumption_and_bootstrap() -> None:
    """TC-CAU-021: Verify Shapiro/Levene auto-selection (Mann-Whitney vs Welch) & Bootstrap CI."""
    datasets, provs = generate_causal_ab_and_did_benchmarks(seed=42)
    assert all(p.pii_scan_passed for p in provs)

    df_ab = datasets["SYNTH_AB_COUPON_EXP_V4"]
    ctrl = df_ab[df_ab["variant"] == "control"]["net_order_value"]
    trt = df_ab[df_ab["variant"] == "treatment"]["net_order_value"]

    # Lognormal right-skewed spend -> Shapiro fails -> auto-selects Mann-Whitney U + Bootstrap CI
    rep_skew = run_ab_test_continuous(ctrl, trt, seed=42)
    assert rep_skew.shapiro_normality_passed is False
    assert "Mann-Whitney" in rep_skew.selected_test_name
    assert rep_skew.is_statistically_significant is True
    assert rep_skew.bootstrap_ci_95_low > 0.0
    assert rep_skew.observed_power >= 0.80

    # Normal Gaussian null-effect sample -> auto-selects Welch's t-test and rejects false lift
    rng = np.random.default_rng(123)
    g1 = rng.normal(loc=50.0, scale=5.0, size=200)
    g2 = rng.normal(loc=50.1, scale=5.0, size=200)
    rep_norm = run_ab_test_continuous(g1, g2, seed=42)
    assert rep_norm.shapiro_normality_passed is True
    assert "Welch" in rep_norm.selected_test_name
    assert rep_norm.is_statistically_significant is False


def test_tc_cau_022_ab_proportion_chi2_and_mde_power() -> None:
    """TC-CAU-022: Verify Chi-Square conversion test, 95% CI, underpowered guard & MDE sizing."""
    rep_sig = run_ab_test_proportion(
        control_conversions=176,
        control_total=800,
        treatment_conversions=228,
        treatment_total=800,
    )
    assert rep_sig.control_rate_pct == 22.0
    assert rep_sig.treatment_rate_pct == 28.5
    assert rep_sig.absolute_lift_pct_pts == 6.5
    assert rep_sig.is_statistically_significant is True
    assert rep_sig.is_adequately_powered is True
    assert rep_sig.ci_95_low_pct_pts > 0.0

    # Small underpowered sample must be flagged as underpowered
    rep_under = run_ab_test_proportion(
        control_conversions=10,
        control_total=50,
        treatment_conversions=12,
        treatment_total=50,
    )
    assert rep_under.is_statistically_significant is False
    assert rep_under.is_adequately_powered is False

    # Pre-experiment MDE planner: 10% baseline, +10% relative lift (to 11%), 80% power -> ~14,750/arm
    mde = compute_ab_sample_size_mde(baseline_rate=0.10, relative_mde=0.10, alpha=0.05, power=0.80)
    assert 14_000 <= mde.required_n_per_arm <= 15_500
    assert mde.required_total_n == mde.required_n_per_arm * 2


def test_tc_cau_023_price_elasticity_log_log_fit() -> None:
    """TC-CAU-023: Verify log-log constant elasticity regression recovers true epsilon = -1.60."""
    prices = np.array([9.9, 11.9, 13.9, 15.9, 17.9, 19.9])
    quantities = 12000.0 * (prices ** (-1.60))
    rep = compute_price_elasticity(prices, quantities)

    assert abs(rep.elasticity_coef - (-1.60)) < 0.01
    assert rep.r_squared >= 0.999
    assert "ELASTIC" in rep.demand_type
    assert rep.lerner_optimal_gross_margin_pct == 62.5


def test_tc_cau_024_store_cannibalization_did_ols() -> None:
    """TC-CAU-024: Isolate true ~-14% cannibalization despite +6% seasonal macro uplift via DID."""
    datasets, _ = generate_causal_ab_and_did_benchmarks(seed=42)
    df_did = datasets["SYNTH_STORE_DID_PANEL_V4"]

    rep = evaluate_store_cannibalization_did(df_did)
    assert rep.treated_store_count == 40
    assert rep.control_store_count == 80
    # Naive before-after diff (~-40 cups) understates cannibalization because macro rose ~+30 cups;
    # True DID isolates ~-70 cups/day (~-14%) with high statistical significance (p < 0.001)
    assert rep.did_causal_effect < rep.naive_before_after_diff
    assert -85.0 <= rep.did_causal_effect <= -55.0
    assert -17.0 <= rep.cannibalization_rate_pct <= -11.0
    assert rep.is_statistically_significant is True
    assert rep.ols_p_value < 0.001
    assert rep.ci_95_high < 0.0


def test_tc_cau_025_code_act_causal_end_to_end() -> None:
    """TC-CAU-025: End-to-end 5-stage Code-Act pipeline running Store DID & A/B Coupon Analysis."""
    datasets, provs = generate_causal_ab_and_did_benchmarks(seed=42)
    agent = CodeActBusinessAgent()

    # 1. Store Cannibalization DID via Code-Act
    res_did = agent.analyze(
        question="使用双重差分法(DID)评估500米内加密新开姐妹店对存量老店日杯量的因果分流率",
        tables=[
            TableInputSpec(
                table_name="store_did_panel",
                source=datasets["SYNTH_STORE_DID_PANEL_V4"],
                industry_domain=provs[1].industry_domain,
                source_category=provs[1].source_category,
                source_description=provs[1].source_description,
                time_span=provs[1].time_span,
                acquisition_method=provs[1].acquisition_method,
                non_negative_cols=("daily_cups", "daily_net_revenue"),
            )
        ],
    )
    assert res_did.plan.industry_domain == "causal_ab_experiment_did"
    assert res_did.audit_report.verdict == "AUDIT_PASSED"
    assert res_did.computed_metrics["is_statistically_significant"] == 1
    assert res_did.computed_metrics["did_causal_effect_cups"] < -50.0

    # 2. Marketing A/B Coupon Experiment via Code-Act
    res_ab = agent.analyze(
        question="对下午茶定向券A/B实验结果进行严谨统计显著性与Bootstrap置信区间检验",
        tables=[
            TableInputSpec(
                table_name="ab_coupon_exp",
                source=datasets["SYNTH_AB_COUPON_EXP_V4"],
                industry_domain=provs[0].industry_domain,
                source_category=provs[0].source_category,
                source_description=provs[0].source_description,
                time_span=provs[0].time_span,
                acquisition_method=provs[0].acquisition_method,
                primary_key="user_id_sha256",
                non_negative_cols=("net_order_value",),
            )
        ],
    )
    assert res_ab.plan.industry_domain == "causal_ab_experiment_did"
    assert res_ab.audit_report.verdict == "AUDIT_PASSED"
    assert res_ab.computed_metrics["is_statistically_significant"] == 1
    assert res_ab.computed_metrics["conversion_lift_pct_pts"] > 0.0
