"""Causal Inference, Rigorous A/B Testing, Price Elasticity & Store Cannibalization DID (v0.4.0)."""

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    anonymize_identifier,
    build_provenance_record,
)


@dataclass(frozen=True)
class ContinuousABTestReport:
    """Rigorous continuous-metric A/B test with assumption checks, Bootstrap CI & power."""

    control_n: int
    treatment_n: int
    control_mean: float
    treatment_mean: float
    absolute_lift: float
    relative_lift_pct: float
    shapiro_normality_passed: bool
    levene_equal_variance_passed: bool
    selected_test_name: str
    test_statistic: float
    p_value: float
    bootstrap_ci_95_low: float
    bootstrap_ci_95_high: float
    cohens_d: float
    observed_power: float
    is_statistically_significant: bool
    is_adequately_powered: bool


@dataclass(frozen=True)
class ProportionABTestReport:
    """Conversion-rate A/B test via Pearson Chi-Square, Z-interval & statistical power."""

    control_n: int
    treatment_n: int
    control_rate_pct: float
    treatment_rate_pct: float
    absolute_lift_pct_pts: float
    relative_lift_pct: float
    chi2_statistic: float
    p_value: float
    ci_95_low_pct_pts: float
    ci_95_high_pct_pts: float
    observed_power: float
    is_statistically_significant: bool
    is_adequately_powered: bool


@dataclass(frozen=True)
class SampleSizeMDEReport:
    """Pre-experiment minimum required sample size calculation for conversion A/B tests."""

    baseline_rate_pct: float
    target_rate_pct: float
    relative_mde_pct: float
    alpha: float
    target_power: float
    required_n_per_arm: int
    required_total_n: int


@dataclass(frozen=True)
class PriceElasticityReport:
    """Log-log price elasticity of demand and Lerner optimal gross margin guidance."""

    observations: int
    elasticity_coef: float
    r_squared: float
    demand_type: str
    lerner_optimal_gross_margin_pct: float | None


@dataclass(frozen=True)
class StoreCannibalizationDIDReport:
    """Difference-in-Differences (DID) causal evaluation of sister-store cannibalization."""

    treated_store_count: int
    control_store_count: int
    treated_pre_mean: float
    treated_post_mean: float
    control_pre_mean: float
    control_post_mean: float
    naive_before_after_diff: float
    did_causal_effect: float
    cannibalization_rate_pct: float
    ols_std_error: float
    ols_p_value: float
    ci_95_low: float
    ci_95_high: float
    is_statistically_significant: bool


def run_ab_test_continuous(
    control_values: pd.Series | np.ndarray | list[float],
    treatment_values: pd.Series | np.ndarray | list[float],
    *,
    alpha: float = 0.05,
    n_bootstrap: int = 1500,
    seed: int = 42,
) -> ContinuousABTestReport:
    """Run automated assumption-checked continuous A/B test with Bootstrap 95% CI & power."""
    ctrl = np.asarray(control_values, dtype=float)
    trt = np.asarray(treatment_values, dtype=float)
    ctrl = ctrl[~np.isnan(ctrl)]
    trt = trt[~np.isnan(trt)]

    if len(ctrl) < 5 or len(trt) < 5:
        raise ValueError("Both control and treatment groups require at least 5 valid observations.")

    rng = np.random.default_rng(seed)

    # 1. Normality check (Shapiro-Wilk on up to 5000 points per arm)
    ctrl_sample = ctrl if len(ctrl) <= 5000 else rng.choice(ctrl, size=5000, replace=False)
    trt_sample = trt if len(trt) <= 5000 else rng.choice(trt, size=5000, replace=False)
    _, p_norm_c = stats.shapiro(ctrl_sample)
    _, p_norm_t = stats.shapiro(trt_sample)
    normality_ok = bool(p_norm_c >= 0.05 and p_norm_t >= 0.05)

    # 2. Variance homogeneity check (Levene)
    _, p_levene = stats.levene(ctrl, trt)
    equal_var_ok = bool(p_levene >= 0.05)

    # 3. Auto-select parametric Welch's t-test vs non-parametric Mann-Whitney U
    if normality_ok:
        test_name = "Welch's Two-Sample t-test"
        stat_val, p_val = stats.ttest_ind(trt, ctrl, equal_var=False)
    else:
        test_name = "Mann-Whitney U Test (Non-Parametric)"
        stat_val, p_val = stats.mannwhitneyu(trt, ctrl, alternative="two-sided")

    c_mean = float(np.mean(ctrl))
    t_mean = float(np.mean(trt))
    abs_lift = t_mean - c_mean
    rel_lift_pct = (abs_lift / abs(c_mean) * 100.0) if abs(c_mean) > 1e-12 else 0.0

    # 4. Deterministic Bootstrap 95% CI for difference in means
    boot_diffs = np.empty(n_bootstrap, dtype=float)
    n_c, n_t = len(ctrl), len(trt)
    for i in range(n_bootstrap):
        c_draw = ctrl[rng.integers(0, n_c, size=n_c)]
        t_draw = trt[rng.integers(0, n_t, size=n_t)]
        boot_diffs[i] = float(np.mean(t_draw) - np.mean(c_draw))
    ci_low, ci_high = np.percentile(boot_diffs, [alpha / 2 * 100.0, (1.0 - alpha / 2) * 100.0])

    # 5. Cohen's d & Observed Statistical Power (normal approximation)
    var_c = float(np.var(ctrl, ddof=1))
    var_t = float(np.var(trt, ddof=1))
    pooled_std = math.sqrt(((n_c - 1) * var_c + (n_t - 1) * var_t) / max(1, n_c + n_t - 2))
    cohens_d = abs_lift / pooled_std if pooled_std > 1e-12 else 0.0

    se_diff = math.sqrt((var_c / n_c) + (var_t / n_t))
    if se_diff > 1e-12:
        z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
        ncp = abs(abs_lift) / se_diff
        obs_power = float(stats.norm.sf(z_crit - ncp) + stats.norm.cdf(-z_crit - ncp))
    else:
        obs_power = 1.0 if abs(abs_lift) > 0 else 0.0

    return ContinuousABTestReport(
        control_n=n_c,
        treatment_n=n_t,
        control_mean=round(c_mean, 4),
        treatment_mean=round(t_mean, 4),
        absolute_lift=round(abs_lift, 4),
        relative_lift_pct=round(rel_lift_pct, 2),
        shapiro_normality_passed=normality_ok,
        levene_equal_variance_passed=equal_var_ok,
        selected_test_name=test_name,
        test_statistic=round(float(stat_val), 4),
        p_value=round(float(p_val), 6),
        bootstrap_ci_95_low=round(float(ci_low), 4),
        bootstrap_ci_95_high=round(float(ci_high), 4),
        cohens_d=round(cohens_d, 4),
        observed_power=round(min(1.0, max(0.0, obs_power)), 4),
        is_statistically_significant=bool(float(p_val) < alpha),
        is_adequately_powered=bool(obs_power >= 0.80),
    )


def run_ab_test_proportion(
    *,
    control_conversions: int,
    control_total: int,
    treatment_conversions: int,
    treatment_total: int,
    alpha: float = 0.05,
) -> ProportionABTestReport:
    """Run Pearson Chi-Square conversion proportion A/B test with 95% CI and power check."""
    if control_total <= 0 or treatment_total <= 0:
        raise ValueError("control_total and treatment_total must be positive.")
    if not (0 <= control_conversions <= control_total) or not (
        0 <= treatment_conversions <= treatment_total
    ):
        raise ValueError("Conversions cannot be negative or exceed total trials.")

    p_c = control_conversions / control_total
    p_t = treatment_conversions / treatment_total
    abs_lift = p_t - p_c
    rel_lift_pct = (abs_lift / p_c * 100.0) if p_c > 0 else 0.0

    table = np.array(
        [
            [control_conversions, control_total - control_conversions],
            [treatment_conversions, treatment_total - treatment_conversions],
        ],
        dtype=float,
    )
    chi2_stat, p_val, _, _ = stats.chi2_contingency(table, correction=False)

    se_unpooled = math.sqrt(
        (p_c * (1.0 - p_c) / control_total) + (p_t * (1.0 - p_t) / treatment_total)
    )
    z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
    ci_low = abs_lift - z_crit * se_unpooled
    ci_high = abs_lift + z_crit * se_unpooled

    if se_unpooled > 1e-12:
        ncp = abs(abs_lift) / se_unpooled
        obs_power = float(stats.norm.sf(z_crit - ncp) + stats.norm.cdf(-z_crit - ncp))
    else:
        obs_power = 0.0

    return ProportionABTestReport(
        control_n=control_total,
        treatment_n=treatment_total,
        control_rate_pct=round(p_c * 100.0, 3),
        treatment_rate_pct=round(p_t * 100.0, 3),
        absolute_lift_pct_pts=round(abs_lift * 100.0, 3),
        relative_lift_pct=round(rel_lift_pct, 2),
        chi2_statistic=round(float(chi2_stat), 4),
        p_value=round(float(p_val), 6),
        ci_95_low_pct_pts=round(ci_low * 100.0, 3),
        ci_95_high_pct_pts=round(ci_high * 100.0, 3),
        observed_power=round(min(1.0, max(0.0, obs_power)), 4),
        is_statistically_significant=bool(float(p_val) < alpha),
        is_adequately_powered=bool(obs_power >= 0.80),
    )


def compute_ab_sample_size_mde(
    *,
    baseline_rate: float,
    relative_mde: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> SampleSizeMDEReport:
    """Calculate minimum required sample size per arm to detect a Relative MDE at target power."""
    if not (0.0 < baseline_rate < 1.0):
        raise ValueError("baseline_rate must lie strictly between 0 and 1.")
    if relative_mde <= 0.0:
        raise ValueError("relative_mde must be positive.")

    p1 = baseline_rate
    p2 = min(0.9999, p1 * (1.0 + relative_mde))
    delta = abs(p2 - p1)
    p_bar = 0.5 * (p1 + p2)

    z_alpha = float(stats.norm.ppf(1.0 - alpha / 2.0))
    z_beta = float(stats.norm.ppf(power))

    num = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
    ) ** 2
    n_per_arm = math.ceil(num / (delta**2))

    return SampleSizeMDEReport(
        baseline_rate_pct=round(p1 * 100.0, 2),
        target_rate_pct=round(p2 * 100.0, 2),
        relative_mde_pct=round(relative_mde * 100.0, 2),
        alpha=alpha,
        target_power=power,
        required_n_per_arm=n_per_arm,
        required_total_n=n_per_arm * 2,
    )


def compute_price_elasticity(
    prices: pd.Series | np.ndarray | list[float],
    quantities: pd.Series | np.ndarray | list[float],
) -> PriceElasticityReport:
    """Estimate constant-elasticity demand coefficient via log-log OLS: ln(Q) = a + e * ln(P)."""
    p_arr = np.asarray(prices, dtype=float)
    q_arr = np.asarray(quantities, dtype=float)
    mask = (~np.isnan(p_arr)) & (~np.isnan(q_arr)) & (p_arr > 0) & (q_arr > 0)
    p_arr, q_arr = p_arr[mask], q_arr[mask]

    if len(p_arr) < 3:
        raise ValueError("At least 3 positive (price, quantity) observations are required.")

    ln_p = np.log(p_arr)
    ln_q = np.log(q_arr)
    slope, intercept = np.polyfit(ln_p, ln_q, 1)
    pred = intercept + slope * ln_p
    ss_res = float(np.sum((ln_q - pred) ** 2))
    ss_tot = float(np.sum((ln_q - np.mean(ln_q)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-12 else 1.0

    abs_e = abs(float(slope))
    if abs_e > 1.05:
        d_type = "ELASTIC (富有弹性：降价促销可放大总营收)"
        lerner_margin = round((1.0 / abs_e) * 100.0, 2)
    elif abs_e < 0.95:
        d_type = "INELASTIC (缺乏弹性：适度提价可增厚利润)"
        lerner_margin = None
    else:
        d_type = "UNIT_ELASTIC (单一弹性)"
        lerner_margin = 100.0

    return PriceElasticityReport(
        observations=len(p_arr),
        elasticity_coef=round(float(slope), 4),
        r_squared=round(float(r2), 4),
        demand_type=d_type,
        lerner_optimal_gross_margin_pct=lerner_margin,
    )


def evaluate_store_cannibalization_did(
    df_panel: pd.DataFrame,
    *,
    treated_col: str = "is_exposed_nearby",
    period_col: str = "is_post",
    outcome_col: str = "daily_cups",
    store_col: str = "store_id",
    alpha: float = 0.05,
) -> StoreCannibalizationDIDReport:
    """Evaluate causal store cannibalization via 2x2 Difference-in-Differences OLS regression."""
    required = {treated_col, period_col, outcome_col, store_col}
    missing = required - set(df_panel.columns)
    if missing:
        raise ValueError(f"Missing required DID panel columns: {sorted(missing)}")

    work = df_panel[[store_col, treated_col, period_col, outcome_col]].dropna().copy()
    work["treated"] = work[treated_col].astype(int)
    work["post"] = work[period_col].astype(int)
    work["did_interaction"] = work["treated"] * work["post"]

    t_pre = float(work[(work["treated"] == 1) & (work["post"] == 0)][outcome_col].mean())
    t_post = float(work[(work["treated"] == 1) & (work["post"] == 1)][outcome_col].mean())
    c_pre = float(work[(work["treated"] == 0) & (work["post"] == 0)][outcome_col].mean())
    c_post = float(work[(work["treated"] == 0) & (work["post"] == 1)][outcome_col].mean())

    naive_diff = t_post - t_pre
    did_effect = (t_post - t_pre) - (c_post - c_pre)
    cannib_rate_pct = (did_effect / t_pre * 100.0) if t_pre > 0 else 0.0

    # OLS with HC1 heteroskedasticity-robust standard errors
    x_mat = sm.add_constant(work[["treated", "post", "did_interaction"]])
    model = sm.OLS(work[outcome_col].astype(float), x_mat).fit(cov_type="HC1")

    se = float(model.bse["did_interaction"])
    p_val = float(model.pvalues["did_interaction"])
    ci = model.conf_int(alpha=alpha).loc["did_interaction"]

    treated_stores = int(work[work["treated"] == 1][store_col].nunique())
    control_stores = int(work[work["treated"] == 0][store_col].nunique())

    return StoreCannibalizationDIDReport(
        treated_store_count=treated_stores,
        control_store_count=control_stores,
        treated_pre_mean=round(t_pre, 2),
        treated_post_mean=round(t_post, 2),
        control_pre_mean=round(c_pre, 2),
        control_post_mean=round(c_post, 2),
        naive_before_after_diff=round(naive_diff, 2),
        did_causal_effect=round(did_effect, 2),
        cannibalization_rate_pct=round(cannib_rate_pct, 2),
        ols_std_error=round(se, 4),
        ols_p_value=round(p_val, 6),
        ci_95_low=round(float(ci.iloc[0]), 2),
        ci_95_high=round(float(ci.iloc[1]), 2),
        is_statistically_significant=bool(p_val < alpha),
    )


def generate_causal_ab_and_did_benchmarks(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Generate two Class-S zero-PII synthetic causal benchmarks (A/B coupon + Store DID panel)."""
    rng = np.random.default_rng(seed)

    # 1. A/B Targeted Afternoon-Tea Coupon Experiment (1,600 anonymized users, right-skewed spend)
    n_arm = 800
    ctrl_spend = np.round(rng.lognormal(mean=2.90, sigma=0.45, size=n_arm), 2)
    # Treatment lifts net basket spend by ~11% (via cross-sell bakery bundle)
    trt_spend = np.round(rng.lognormal(mean=3.01, sigma=0.45, size=n_arm), 2)
    ctrl_conv = (rng.random(n_arm) < 0.22).astype(int)
    trt_conv = (rng.random(n_arm) < 0.285).astype(int)

    df_ab = pd.DataFrame(
        {
            "user_id_sha256": [anonymize_identifier(f"AB_USER_{i:05d}") for i in range(n_arm * 2)],
            "variant": ["control"] * n_arm + ["treatment"] * n_arm,
            "converted": np.concatenate([ctrl_conv, trt_conv]),
            "net_order_value": np.concatenate([ctrl_spend, trt_spend]),
        }
    )

    # 2. Store Cannibalization DID Panel (120 incumbent stores x 2 periods = 240 rows)
    # 40 exposed stores (new sister store opened within 500m) vs 80 unexposed control stores.
    # Seasonal summer uplift = +30 cups/day (+6%); True causal cannibalization = -70 cups/day (-14%).
    n_treated = 40
    n_control = 80
    panel_rows: list[dict[str, object]] = []
    for idx in range(1, n_treated + n_control + 1):
        is_exp = 1 if idx <= n_treated else 0
        base_cups = float(rng.normal(loc=500.0, scale=45.0))
        pre_cups = round(max(150.0, base_cups + float(rng.normal(0.0, 12.0))), 2)
        seasonal_shift = 30.0
        causal_cannib = -70.0 if is_exp == 1 else 0.0
        post_cups = round(
            max(100.0, base_cups + seasonal_shift + causal_cannib + float(rng.normal(0.0, 14.0))),
            2,
        )
        sid = f"INC-STR-{idx:03d}"
        panel_rows.append(
            {
                "store_id": sid,
                "is_exposed_nearby": is_exp,
                "is_post": 0,
                "daily_cups": pre_cups,
                "daily_net_revenue": round(pre_cups * 12.2, 2),
            }
        )
        panel_rows.append(
            {
                "store_id": sid,
                "is_exposed_nearby": is_exp,
                "is_post": 1,
                "daily_cups": post_cups,
                "daily_net_revenue": round(post_cups * 12.0, 2),
            }
        )
    df_did = pd.DataFrame(panel_rows)

    prov_ab = build_provenance_record(
        df_ab,
        dataset_id="SYNTH_AB_COUPON_EXP_V4",
        industry_domain="全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)",
        source_description="1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据）",
        time_span="2026-10-01 to 2026-10-14 (14-Day Randomized Experiment)",
        acquisition_method="ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)",
    )
    prov_did = build_provenance_record(
        df_did,
        dataset_id="SYNTH_STORE_DID_PANEL_V4",
        industry_domain="连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应",
        time_span="2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel",
        acquisition_method="ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)",
    )
    return (
        {"SYNTH_AB_COUPON_EXP_V4": df_ab, "SYNTH_STORE_DID_PANEL_V4": df_did},
        [prov_ab, prov_did],
    )
