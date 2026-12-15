"""Three-Statement DuPont ROE, 10,000-Trial Monte Carlo Risk & Adtributor Root-Cause Engine (v0.6.0)."""

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    build_provenance_record,
)


@dataclass(frozen=True)
class ThreeStatementDuPontReport:
    """Three-statement accounting reconciliation and 5-factor DuPont ROE decomposition."""

    balance_sheet_reconciled: bool
    income_statement_reconciled: bool
    cash_flow_reconciled: bool
    all_identities_reconciled: bool
    gross_margin_pct: float
    ebit_margin_pct: float
    net_profit_margin_pct: float
    tax_burden_ratio: float
    interest_burden_ratio: float
    asset_turnover: float
    equity_multiplier: float
    roa_pct: float
    roe_pct: float
    dupont_reconstructed_roe_pct: float
    dupont_closure_error_pct: float
    debt_to_asset_ratio_pct: float
    cfo_to_net_income_ratio: float


@dataclass(frozen=True)
class MonteCarloRiskReport:
    """10,000-trial Monte Carlo NPV/IRR risk distribution and Spearman tornado sensitivity."""

    n_simulations: int
    prob_npv_positive_pct: float
    mean_npv: float
    std_npv: float
    p5_npv_var: float
    p50_npv: float
    p95_npv: float
    mean_irr_pct: float
    p5_irr_pct: float
    p95_irr_pct: float
    top_risk_driver: str
    tornado_sensitivity_table: pd.DataFrame


@dataclass(frozen=True)
class AdtributorRootCauseReport:
    """Adtributor multi-dimensional anomaly root-cause drill-down report."""

    total_baseline: float
    total_actual: float
    total_delta: float
    total_delta_pct: float
    anomaly_direction: str
    top_single_dimension: str
    top_single_slice: str
    top_single_explanatory_power_pct: float
    top_interaction_culprit: str
    top_interaction_explanatory_power_pct: float
    dimension_surprise_ranking: pd.DataFrame
    top_root_cause_slices: pd.DataFrame


def analyze_three_statements_and_dupont(
    *,
    revenue: float,
    cogs: float,
    operating_expenses: float,
    interest_expense: float,
    tax_expense: float,
    net_income: float,
    total_assets: float,
    total_liabilities: float,
    shareholders_equity: float,
    beginning_cash: float,
    cfo: float,
    cfi: float,
    cff: float,
    ending_cash: float,
    tolerance: float = 0.05,
) -> ThreeStatementDuPontReport:
    """Reconcile Income, Balance Sheet & Cash Flow statements and decompose 5-factor DuPont ROE."""
    if revenue <= 0 or total_assets <= 0 or shareholders_equity <= 0:
        raise ValueError("revenue, total_assets, and shareholders_equity must be positive.")

    ebit = revenue - cogs - operating_expenses
    ebt = ebit - interest_expense
    calc_net_income = ebt - tax_expense

    bs_ok = abs(total_assets - (total_liabilities + shareholders_equity)) <= tolerance
    is_ok = abs(calc_net_income - net_income) <= tolerance
    cf_ok = abs((beginning_cash + cfo + cfi + cff) - ending_cash) <= tolerance

    gross_margin_pct = ((revenue - cogs) / revenue) * 100.0
    ebit_margin_pct = (ebit / revenue) * 100.0
    net_margin_pct = (net_income / revenue) * 100.0

    tax_burden = (net_income / ebt) if abs(ebt) > 1e-9 else 0.0
    interest_burden = (ebt / ebit) if abs(ebit) > 1e-9 else 0.0
    asset_turnover = revenue / total_assets
    equity_multiplier = total_assets / shareholders_equity

    roa_pct = (net_income / total_assets) * 100.0
    roe_pct = (net_income / shareholders_equity) * 100.0

    # 5-Factor DuPont identity: TaxBurden * InterestBurden * EBITMargin * AssetTurnover * EquityMultiplier
    dupont_roe_pct = (
        tax_burden * interest_burden * (ebit_margin_pct / 100.0) * asset_turnover * equity_multiplier
    ) * 100.0
    closure_err = abs(dupont_roe_pct - roe_pct)

    debt_ratio_pct = (total_liabilities / total_assets) * 100.0
    cfo_quality = (cfo / net_income) if abs(net_income) > 1e-9 else 0.0

    return ThreeStatementDuPontReport(
        balance_sheet_reconciled=bs_ok,
        income_statement_reconciled=is_ok,
        cash_flow_reconciled=cf_ok,
        all_identities_reconciled=bool(bs_ok and is_ok and cf_ok),
        gross_margin_pct=round(gross_margin_pct, 2),
        ebit_margin_pct=round(ebit_margin_pct, 2),
        net_profit_margin_pct=round(net_margin_pct, 2),
        tax_burden_ratio=round(tax_burden, 4),
        interest_burden_ratio=round(interest_burden, 4),
        asset_turnover=round(asset_turnover, 4),
        equity_multiplier=round(equity_multiplier, 4),
        roa_pct=round(roa_pct, 2),
        roe_pct=round(roe_pct, 2),
        dupont_reconstructed_roe_pct=round(dupont_roe_pct, 2),
        dupont_closure_error_pct=round(closure_err, 6),
        debt_to_asset_ratio_pct=round(debt_ratio_pct, 2),
        cfo_to_net_income_ratio=round(cfo_quality, 3),
    )


def _vectorized_bisection_irr(cashflows: np.ndarray, n_iters: int = 32) -> np.ndarray:
    """Fast vectorized bisection IRR solver for N x (T+1) project cash flow matrices."""
    n_sim, n_cols = cashflows.shape
    t_idx = np.arange(n_cols, dtype=float)[None, :]  # (1, T+1)
    low = np.full(n_sim, -0.50, dtype=float)
    high = np.full(n_sim, 2.50, dtype=float)

    for _ in range(n_iters):
        mid = 0.5 * (low + high)
        disc = (1.0 + mid[:, None]) ** t_idx
        npv_mid = np.sum(cashflows / disc, axis=1)
        pos_mask = npv_mid > 0.0
        low = np.where(pos_mask, mid, low)
        high = np.where(pos_mask, high, mid)
    return 0.5 * (low + high)


def run_monte_carlo_npv_irr(
    *,
    capex_mean: float,
    capex_std: float,
    year1_rev_mean: float,
    year1_rev_std: float,
    growth_mean: float,
    growth_std: float,
    fcf_margin_mean: float,
    fcf_margin_std: float,
    wacc_mean: float = 0.10,
    wacc_std: float = 0.012,
    horizon_years: int = 5,
    terminal_fcf_multiple: float = 4.0,
    n_simulations: int = 10_000,
    seed: int = 42,
) -> MonteCarloRiskReport:
    """Run vectorized 10,000-trial Monte Carlo NPV/IRR simulation with Spearman tornado ranking."""
    if n_simulations < 500 or horizon_years < 2:
        raise ValueError("n_simulations must be >= 500 and horizon_years >= 2.")

    rng = np.random.default_rng(seed)
    capex = np.clip(rng.normal(capex_mean, capex_std, size=n_simulations), capex_mean * 0.4, None)
    y1_rev = np.clip(
        rng.normal(year1_rev_mean, year1_rev_std, size=n_simulations), year1_rev_mean * 0.2, None
    )
    growth = np.clip(rng.normal(growth_mean, growth_std, size=n_simulations), -0.35, 0.80)
    margin = np.clip(rng.normal(fcf_margin_mean, fcf_margin_std, size=n_simulations), -0.25, 0.70)
    wacc = np.clip(rng.normal(wacc_mean, wacc_std, size=n_simulations), 0.03, 0.30)

    # Cash flow matrix: col 0 = -capex, cols 1..H = yearly FCF (+ terminal value in final year)
    cfs = np.zeros((n_simulations, horizon_years + 1), dtype=float)
    cfs[:, 0] = -capex
    rev_t = y1_rev.copy()
    for yr in range(1, horizon_years + 1):
        if yr > 1:
            rev_t = rev_t * (1.0 + growth)
        fcf_t = rev_t * margin
        if yr == horizon_years:
            fcf_t = fcf_t + np.maximum(0.0, fcf_t) * terminal_fcf_multiple
        cfs[:, yr] = fcf_t

    t_idx = np.arange(horizon_years + 1, dtype=float)[None, :]
    disc_factors = (1.0 + wacc[:, None]) ** t_idx
    npvs = np.sum(cfs / disc_factors, axis=1)
    irrs = _vectorized_bisection_irr(cfs) * 100.0

    prob_pos = float(np.mean(npvs > 0.0) * 100.0)
    p5, p50, p95 = np.percentile(npvs, [5, 50, 95])
    irr_p5, irr_p95 = np.percentile(irrs, [5, 95])

    # Spearman rank correlation tornado sensitivity
    factors = {
        "year1_revenue": y1_rev,
        "fcf_margin": margin,
        "annual_growth_rate": growth,
        "initial_capex": capex,
        "wacc_discount_rate": wacc,
    }
    sens_rows: list[dict[str, object]] = []
    for name, arr in factors.items():
        rho, _ = stats.spearmanr(arr, npvs)
        rho_val = 0.0 if math.isnan(float(rho)) else float(rho)
        sens_rows.append(
            {
                "risk_factor": name,
                "spearman_corr_with_npv": round(rho_val, 4),
                "abs_impact": round(abs(rho_val), 4),
                "direction": "UPSIDE_DRIVER" if rho_val >= 0 else "DOWNSIDE_COST_DRIVER",
            }
        )
    tornado = pd.DataFrame(sens_rows).sort_values("abs_impact", ascending=False).reset_index(drop=True)
    total_abs = float(tornado["abs_impact"].sum())
    tornado["variance_share_pct"] = (
        (tornado["abs_impact"] / total_abs * 100.0).round(2) if total_abs > 0 else 0.0
    )

    return MonteCarloRiskReport(
        n_simulations=n_simulations,
        prob_npv_positive_pct=round(prob_pos, 2),
        mean_npv=round(float(np.mean(npvs)), 2),
        std_npv=round(float(np.std(npvs, ddof=1)), 2),
        p5_npv_var=round(float(p5), 2),
        p50_npv=round(float(p50), 2),
        p95_npv=round(float(p95), 2),
        mean_irr_pct=round(float(np.mean(irrs)), 2),
        p5_irr_pct=round(float(irr_p5), 2),
        p95_irr_pct=round(float(irr_p95), 2),
        top_risk_driver=str(tornado.iloc[0]["risk_factor"]),
        tornado_sensitivity_table=tornado,
    )


def _js_divergence_term(p: float, q: float) -> float:
    """Single-element Jensen-Shannon divergence contribution (bits)."""
    eps = 1e-12
    p_s = max(eps, p)
    q_s = max(eps, q)
    m = 0.5 * (p_s + q_s)
    return 0.5 * (p_s * math.log2(p_s / m) + q_s * math.log2(q_s / m))


def run_adtributor_root_cause(
    df_cube: pd.DataFrame,
    *,
    dim_cols: list[str],
    baseline_col: str = "baseline_revenue",
    actual_col: str = "actual_revenue",
    top_n: int = 8,
) -> AdtributorRootCauseReport:
    """Pinpoint multi-dimensional metric anomaly root causes via Adtributor (EP + JSD Surprise)."""
    missing = (set(dim_cols) | {baseline_col, actual_col}) - set(df_cube.columns)
    if missing:
        raise ValueError(f"Missing columns for Adtributor drill-down: {sorted(missing)}")

    work = df_cube[[*dim_cols, baseline_col, actual_col]].dropna().copy()
    tot_base = float(work[baseline_col].sum())
    tot_act = float(work[actual_col].sum())
    tot_delta = tot_act - tot_base
    if abs(tot_delta) < 1e-9:
        raise ValueError("Total actual equals baseline; no metric anomaly to attribute.")

    tot_delta_pct = (tot_delta / tot_base * 100.0) if abs(tot_base) > 1e-9 else 0.0
    direction = "DROP (指标下跌异动)" if tot_delta < 0 else "SURGE (指标暴涨异动)"

    dim_rows: list[dict[str, object]] = []
    slice_rows: list[dict[str, object]] = []

    for dim in dim_cols:
        grp = work.groupby(dim, as_index=False)[[baseline_col, actual_col]].sum()
        dim_surprise = 0.0
        for _, row in grp.iterrows():
            b_val = float(row[baseline_col])
            a_val = float(row[actual_col])
            delta = a_val - b_val
            p_share = b_val / tot_base if tot_base > 0 else 0.0
            q_share = a_val / tot_act if tot_act > 0 else 0.0
            surprise = _js_divergence_term(p_share, q_share)
            dim_surprise += surprise
            ep_pct = (delta / tot_delta) * 100.0
            same_dir = (delta * tot_delta) > 0
            slice_rows.append(
                {
                    "dimension": dim,
                    "slice_value": str(row[dim]),
                    "baseline": round(b_val, 2),
                    "actual": round(a_val, 2),
                    "delta": round(delta, 2),
                    "delta_pct": round((delta / b_val * 100.0) if b_val > 0 else 0.0, 2),
                    "explanatory_power_pct": round(ep_pct, 2),
                    "js_surprise": round(surprise, 6),
                    "same_direction": same_dir,
                }
            )
        dim_rows.append({"dimension": dim, "total_js_surprise": round(dim_surprise, 6)})

    dim_rank_df = (
        pd.DataFrame(dim_rows).sort_values("total_js_surprise", ascending=False).reset_index(drop=True)
    )
    slices_df = pd.DataFrame(slice_rows)
    same_dir_slices = (
        slices_df[slices_df["same_direction"]]
        .sort_values(["explanatory_power_pct", "js_surprise"], ascending=False)
        .reset_index(drop=True)
    )

    top_dim = str(dim_rank_df.iloc[0]["dimension"])
    top_slice_row = same_dir_slices.iloc[0]
    top_single_slice = f"{top_slice_row['dimension']}={top_slice_row['slice_value']}"
    top_single_ep = float(top_slice_row["explanatory_power_pct"])

    # 2-Way multi-dimensional interaction drill-down across top 2 surprising dimensions
    best_pair_name = top_single_slice
    best_pair_ep = top_single_ep
    if len(dim_cols) >= 2:
        top_two_dims = dim_rank_df["dimension"].head(2).tolist()
        d1, d2 = str(top_two_dims[0]), str(top_two_dims[1])
        pair_grp = work.groupby([d1, d2], as_index=False)[[baseline_col, actual_col]].sum()
        pair_grp["delta"] = pair_grp[actual_col] - pair_grp[baseline_col]
        pair_grp["ep_pct"] = (pair_grp["delta"] / tot_delta) * 100.0
        pair_grp = pair_grp[(pair_grp["delta"] * tot_delta) > 0].sort_values(
            "ep_pct", ascending=False
        )
        if not pair_grp.empty:
            p_top = pair_grp.iloc[0]
            best_pair_name = f"{d1}={p_top[d1]} | {d2}={p_top[d2]}"
            best_pair_ep = round(float(p_top["ep_pct"]), 2)

    return AdtributorRootCauseReport(
        total_baseline=round(tot_base, 2),
        total_actual=round(tot_act, 2),
        total_delta=round(tot_delta, 2),
        total_delta_pct=round(tot_delta_pct, 2),
        anomaly_direction=direction,
        top_single_dimension=top_dim,
        top_single_slice=top_single_slice,
        top_single_explanatory_power_pct=round(top_single_ep, 2),
        top_interaction_culprit=best_pair_name,
        top_interaction_explanatory_power_pct=round(best_pair_ep, 2),
        dimension_surprise_ranking=dim_rank_df,
        top_root_cause_slices=same_dir_slices.head(top_n).reset_index(drop=True),
    )


def generate_root_cause_anomaly_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Generate a 192-cell Class-S multi-dimensional cube with an injected East×Delivery collapse."""
    rng = np.random.default_rng(seed)
    regions = ["East", "North", "South", "West"]
    channels = ["MiniApp_Pickup", "Delivery", "DineIn"]
    categories = ["Signature_Coffee", "Tea_Beverage", "Bakery_Food", "Merchandise"]
    store_tiers = ["Tier1", "NewTier1", "Tier2", "Tier3"]

    rows: list[dict[str, object]] = []
    for reg in regions:
        for ch in channels:
            for cat in categories:
                for tier in store_tiers:
                    reg_w = 1.6 if reg == "East" else 1.0
                    ch_w = 1.5 if ch == "Delivery" else 1.0
                    cat_w = 1.8 if cat == "Signature_Coffee" else 0.85
                    base_rev = round(
                        12000.0 * reg_w * ch_w * cat_w * float(rng.uniform(0.85, 1.15)), 2
                    )
                    # Normal +/-1.5% noise everywhere EXCEPT injected -58% shock in East × Delivery
                    if reg == "East" and ch == "Delivery":
                        shock = 0.42 if cat == "Signature_Coffee" else 0.58
                        act_rev = round(base_rev * shock, 2)
                    else:
                        act_rev = round(base_rev * float(rng.uniform(0.985, 1.015)), 2)
                    rows.append(
                        {
                            "region": reg,
                            "channel": ch,
                            "category": cat,
                            "store_tier": tier,
                            "baseline_revenue": base_rev,
                            "actual_revenue": act_rev,
                        }
                    )
    df_cube = pd.DataFrame(rows)
    prov = build_provenance_record(
        df_cube,
        dataset_id="SYNTH_ANOMALY_CUBE_V6",
        industry_domain="全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据）",
        time_span="2026-W42 Expected vs Actual Multi-Dim Cube",
        acquisition_method="ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)",
    )
    return df_cube, prov
