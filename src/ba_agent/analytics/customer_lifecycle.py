"""Customer Lifecycle Analytics Engine (v0.3.0): Cohort Retention, LTV Decay, RFM & Pareto/Gini."""

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    anonymize_identifier,
    build_provenance_record,
)


@dataclass(frozen=True)
class CohortLTVReport:
    """N-period cohort retention matrix, empirical ARPU curve, and exponential LTV projection."""

    cohort_count: int
    total_unique_customers: int
    max_period_index: int
    avg_period_1_retention_pct: float
    avg_period_3_retention_pct: float | None
    decay_rate_lambda: float
    fit_r_squared: float
    observed_m0_arpu: float
    projected_12m_ltv: float
    retention_matrix: pd.DataFrame
    cumulative_arpu_matrix: pd.DataFrame


@dataclass(frozen=True)
class RFMSegmentationReport:
    """Five-segment RFM customer value clustering report with exact accounting closure."""

    snapshot_date: str
    total_customers: int
    total_net_revenue: float
    segment_summary: pd.DataFrame
    customer_rfm_table: pd.DataFrame
    champion_customer_share_pct: float
    champion_revenue_share_pct: float
    at_risk_high_value_count: int
    subsidy_sensitive_count: int
    accounting_closed: bool


@dataclass(frozen=True)
class ParetoGiniReport:
    """Pareto (80/20) Lorenz curve concentration and Gini/HHI risk diagnostic report."""

    entity_col: str
    value_col: str
    total_entities: int
    total_value: float
    top_20_pct_entity_value_share_pct: float
    entities_for_80_pct_value_share_pct: float
    gini_coefficient: float
    hhi_index: float
    concentration_risk_level: str


def compute_cohort_retention_and_ltv(
    df: pd.DataFrame,
    *,
    customer_col: str = "member_id_sha256",
    date_col: str = "order_date",
    revenue_col: str = "net_amount",
) -> CohortLTVReport:
    """Compute monthly acquisition cohort retention rates and fit exponential LTV decay curve."""
    required = {customer_col, date_col, revenue_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns for cohort analysis: {sorted(missing)}")

    work = df[[customer_col, date_col, revenue_col]].dropna().copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
    work = work.dropna(subset=[date_col]).copy()
    if work.empty:
        raise ValueError("No valid dated transactions available for cohort analysis.")

    work["order_month"] = work[date_col].dt.to_period("M")
    first_month = work.groupby(customer_col)["order_month"].transform("min")
    work["cohort_month"] = first_month
    work["period_index"] = (work["order_month"] - work["cohort_month"]).apply(lambda p: int(p.n))

    # Active customers per (cohort, period_index)
    cohort_users = (
        work.groupby(["cohort_month", "period_index"])[customer_col]
        .nunique()
        .unstack(fill_value=0)
    )
    cohort_sizes = cohort_users[0].astype(float)
    retention_matrix = cohort_users.divide(cohort_sizes, axis=0).mul(100.0).round(2)

    # Empirical cumulative ARPU (LTV) per cohort
    cohort_rev = (
        work.groupby(["cohort_month", "period_index"])[revenue_col]
        .sum()
        .unstack(fill_value=0.0)
    )
    cum_rev = cohort_rev.cumsum(axis=1)
    cum_arpu_matrix = cum_rev.divide(cohort_sizes, axis=0).round(2)

    # Mask structurally unobserved future periods (right lower triangle) as NaN
    cohort_list = sorted(cohort_users.index.tolist())
    max_cohort = max(cohort_list)
    for cm in cohort_list:
        max_obs_p = int((max_cohort - cm).n)
        for col_p in retention_matrix.columns:
            if int(col_p) > max_obs_p:
                retention_matrix.loc[cm, col_p] = np.nan
                cum_arpu_matrix.loc[cm, col_p] = np.nan

    avg_retention_by_period = retention_matrix.mean(axis=0, skipna=True)
    m1_ret = (
        round(float(avg_retention_by_period.loc[1]), 2)
        if 1 in avg_retention_by_period.index and not pd.isna(avg_retention_by_period.loc[1])
        else 0.0
    )
    m3_ret: float | None = None
    if 3 in avg_retention_by_period.index and not pd.isna(avg_retention_by_period.loc[3]):
        m3_ret = round(float(avg_retention_by_period.loc[3]), 2)

    # Fit exponential retention decay: R(t) = R0 * exp(-lambda * t) over t >= 0 with positive retention
    valid_pts = avg_retention_by_period.dropna()
    valid_pts = valid_pts[valid_pts > 0]
    t_vals = np.array([float(t) for t in valid_pts.index], dtype=float)
    r_vals = np.array([float(v) / 100.0 for v in valid_pts.values], dtype=float)

    if len(t_vals) >= 2:
        # Weighted log-linear regression anchored on empirical retention points
        y_log = np.log(r_vals)
        slope, intercept = np.polyfit(t_vals, y_log, 1)
        decay_lambda = max(0.01, float(-slope))
        pred_r = np.clip(np.exp(intercept - decay_lambda * t_vals), 0.0, 1.0)
        ss_res = float(np.sum((r_vals - pred_r) ** 2))
        ss_tot = float(np.sum((r_vals - np.mean(r_vals)) ** 2))
        r_squared = round(1.0 - (ss_res / ss_tot), 4) if ss_tot > 1e-12 else 1.0
    else:
        decay_lambda = 0.25
        r_squared = 1.0

    # Active-user monthly spend at Period 0 (and empirical average monthly spend per active user)
    m0_arpu = round(float(cum_arpu_matrix[0].mean()), 2)
    monthly_active_rev = (
        work.groupby(["cohort_month", "period_index"])[revenue_col].sum()
        / work.groupby(["cohort_month", "period_index"])[customer_col].nunique()
    )
    avg_active_monthly_spend = float(monthly_active_rev.mean())

    # Project 12-month cumulative LTV: Month 0 observed + Sum_{t=1..11} avg_spend * exp(-lambda * t)
    projected_future = sum(
        avg_active_monthly_spend * math.exp(-decay_lambda * t) for t in range(1, 12)
    )
    projected_12m_ltv = round(m0_arpu + projected_future, 2)

    # Convert PeriodIndex to string for clean JSON/DuckDB/display serialization
    retention_matrix.index = retention_matrix.index.astype(str)
    cum_arpu_matrix.index = cum_arpu_matrix.index.astype(str)

    return CohortLTVReport(
        cohort_count=len(cohort_list),
        total_unique_customers=int(work[customer_col].nunique()),
        max_period_index=int(max(retention_matrix.columns)),
        avg_period_1_retention_pct=m1_ret,
        avg_period_3_retention_pct=m3_ret,
        decay_rate_lambda=round(decay_lambda, 4),
        fit_r_squared=r_squared,
        observed_m0_arpu=m0_arpu,
        projected_12m_ltv=projected_12m_ltv,
        retention_matrix=retention_matrix,
        cumulative_arpu_matrix=cum_arpu_matrix,
    )


def _rank_quantile_score(series: pd.Series, *, ascending: bool) -> pd.Series:
    """Assign robust 1..5 quantile scores using rank percentages (never fails on heavy ties)."""
    ranks = series.rank(method="average", ascending=ascending, pct=True)
    scores = np.ceil(ranks * 5.0).clip(1, 5).astype(int)
    return pd.Series(scores, index=series.index)


def compute_rfm_segmentation(
    df: pd.DataFrame,
    *,
    customer_col: str = "member_id_sha256",
    date_col: str = "order_date",
    revenue_col: str = "net_amount",
    gross_col: str | None = "gross_amount",
    snapshot_date: str | None = None,
) -> RFMSegmentationReport:
    """Compute 5-tier RFM customer value segmentation with exact customer & revenue closure."""
    required = {customer_col, date_col, revenue_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns for RFM segmentation: {sorted(missing)}")

    work = df.copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
    work = work.dropna(subset=[customer_col, date_col, revenue_col]).copy()
    if work.empty:
        raise ValueError("No valid rows available for RFM segmentation.")

    ref_ts = (
        pd.Timestamp(snapshot_date)
        if snapshot_date is not None
        else work[date_col].max() + pd.Timedelta(days=1)
    )

    agg_dict: dict[str, tuple[str, str]] = {
        "last_order_date": (date_col, "max"),
        "frequency": (date_col, "count"),
        "monetary": (revenue_col, "sum"),
    }
    has_gross = bool(gross_col and gross_col in work.columns)
    if has_gross and gross_col is not None:
        agg_dict["gross_sum"] = (gross_col, "sum")

    rfm = work.groupby(customer_col).agg(**agg_dict).reset_index()
    rfm["recency_days"] = (ref_ts - rfm["last_order_date"]).dt.days.clip(lower=0).astype(int)
    rfm["monetary"] = rfm["monetary"].round(2)

    if has_gross:
        rfm["avg_discount_rate"] = np.where(
            rfm["gross_sum"] > 0,
            (1.0 - (rfm["monetary"] / rfm["gross_sum"])).clip(0.0, 1.0),
            0.0,
        ).round(4)
    else:
        rfm["avg_discount_rate"] = 0.0

    # Lower recency days -> higher R score (5 = most recent)
    rfm["r_score"] = _rank_quantile_score(rfm["recency_days"], ascending=False)
    rfm["f_score"] = _rank_quantile_score(rfm["frequency"], ascending=True)
    rfm["m_score"] = _rank_quantile_score(rfm["monetary"], ascending=True)
    rfm["rfm_total_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def _classify_row(row: pd.Series) -> str:
        r_s = int(row["r_score"])
        f_s = int(row["f_score"])
        m_s = int(row["m_score"])
        disc = float(row["avg_discount_rate"])
        if r_s >= 4 and f_s >= 4 and m_s >= 4:
            return "Champions (高净值核心客)"
        if r_s <= 2 and (m_s >= 4 or f_s >= 4):
            return "At-Risk High Value (高价值沉睡预警客)"
        if disc >= 0.35 and m_s <= 2:
            return "Subsidy-Sensitive (高补贴低毛利羊毛客)"
        if r_s >= 3 and f_s >= 3:
            return "Loyal & Potential (高潜成长客)"
        return "Standard / Hibernating (常规与待唤醒长尾客)"

    rfm["segment"] = rfm.apply(_classify_row, axis=1)

    total_customers = len(rfm)
    total_revenue = round(float(rfm["monetary"].sum()), 2)

    summary = (
        rfm.groupby("segment", as_index=False)
        .agg(
            customer_count=(customer_col, "count"),
            revenue_sum=("monetary", "sum"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            avg_discount_rate=("avg_discount_rate", "mean"),
        )
        .sort_values("revenue_sum", ascending=False)
        .reset_index(drop=True)
    )
    summary["revenue_sum"] = summary["revenue_sum"].round(2)
    summary["customer_share_pct"] = (summary["customer_count"] / total_customers * 100.0).round(2)
    summary["revenue_share_pct"] = (
        (summary["revenue_sum"] / total_revenue * 100.0).round(2) if total_revenue > 0 else 0.0
    )
    summary["avg_recency_days"] = summary["avg_recency_days"].round(1)
    summary["avg_frequency"] = summary["avg_frequency"].round(2)
    summary["avg_monetary"] = summary["avg_monetary"].round(2)
    summary["avg_discount_rate"] = (summary["avg_discount_rate"] * 100.0).round(2)

    champ_rows = summary[summary["segment"] == "Champions (高净值核心客)"]
    champ_cust_share = float(champ_rows["customer_share_pct"].iloc[0]) if not champ_rows.empty else 0.0
    champ_rev_share = float(champ_rows["revenue_share_pct"].iloc[0]) if not champ_rows.empty else 0.0

    at_risk_rows = summary[summary["segment"] == "At-Risk High Value (高价值沉睡预警客)"]
    at_risk_cnt = int(at_risk_rows["customer_count"].iloc[0]) if not at_risk_rows.empty else 0

    sub_rows = summary[summary["segment"] == "Subsidy-Sensitive (高补贴低毛利羊毛客)"]
    sub_cnt = int(sub_rows["customer_count"].iloc[0]) if not sub_rows.empty else 0

    closed = (
        int(summary["customer_count"].sum()) == total_customers
        and abs(round(float(summary["revenue_sum"].sum()), 2) - total_revenue) <= 0.05
    )

    return RFMSegmentationReport(
        snapshot_date=ref_ts.strftime("%Y-%m-%d"),
        total_customers=total_customers,
        total_net_revenue=total_revenue,
        segment_summary=summary,
        customer_rfm_table=rfm,
        champion_customer_share_pct=round(champ_cust_share, 2),
        champion_revenue_share_pct=round(champ_rev_share, 2),
        at_risk_high_value_count=at_risk_cnt,
        subsidy_sensitive_count=sub_cnt,
        accounting_closed=closed,
    )


def compute_pareto_gini_concentration(
    df: pd.DataFrame,
    *,
    entity_col: str,
    value_col: str,
) -> ParetoGiniReport:
    """Compute Pareto 80/20 ratio, exact Gini coefficient (Lorenz curve), and HHI concentration."""
    if entity_col not in df.columns or value_col not in df.columns:
        raise ValueError(f"Columns '{entity_col}' and '{value_col}' are required.")

    agg = (
        df.groupby(entity_col, as_index=False)[value_col]
        .sum()
        .rename(columns={value_col: "entity_value"})
    )
    agg = agg[agg["entity_value"] > 0].copy()
    if agg.empty:
        raise ValueError("No positive entity values found for Pareto/Gini calculation.")

    n = len(agg)
    total_val = float(agg["entity_value"].sum())

    # Descending order for Pareto Top 20% and 80% threshold
    desc_vals = np.sort(agg["entity_value"].to_numpy(dtype=float))[::-1]
    top_k = max(1, int(round(n * 0.20)))
    top_20_share = float(desc_vals[:top_k].sum() / total_val * 100.0)

    cum_val_pct = np.cumsum(desc_vals) / total_val
    idx_80 = int(np.searchsorted(cum_val_pct, 0.80))
    entities_for_80_pct = float(min(n, idx_80 + 1) / n * 100.0)

    # Exact Gini coefficient over ascending sorted positive values:
    # G = (2 * sum_{i=1..n} i * x_i) / (n * sum(x)) - (n + 1) / n
    asc_vals = desc_vals[::-1]
    idx_arr = np.arange(1, n + 1, dtype=float)
    gini = float((2.0 * np.sum(idx_arr * asc_vals)) / (n * total_val) - (n + 1.0) / n)
    gini = max(0.0, min(1.0, gini))

    # HHI (0 to 10,000 scale)
    shares_pct = (asc_vals / total_val) * 100.0
    hhi = float(np.sum(shares_pct**2))

    if gini >= 0.55 or top_20_share >= 75.0:
        risk_level = "HIGH_DEPENDENCY (头部高度集中风险)"
    elif gini >= 0.35 or top_20_share >= 50.0:
        risk_level = "MODERATE (典型帕累托二八结构)"
    else:
        risk_level = "LOW (分散均衡结构)"

    return ParetoGiniReport(
        entity_col=entity_col,
        value_col=value_col,
        total_entities=n,
        total_value=round(total_val, 2),
        top_20_pct_entity_value_share_pct=round(top_20_share, 2),
        entities_for_80_pct_value_share_pct=round(entities_for_80_pct, 2),
        gini_coefficient=round(gini, 4),
        hhi_index=round(hhi, 2),
        concentration_risk_level=risk_level,
    )


def generate_customer_lifecycle_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Generate a 3,600-row 6-month multi-cohort zero-PII customer transaction benchmark (Class-S).

    Includes 600 salted-SHA256 anonymized members across 6 monthly cohorts (2026-04 to 2026-09)
    spanning 4 behavioral personas (Champions, Loyal, At-Risk High-Value, Subsidy-Sensitive).
    """
    rng = np.random.default_rng(seed)
    n_members = 600
    cohort_months = ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]
    personas = ["champion", "loyal", "at_risk_hv", "subsidy_hunter", "standard"]
    persona_probs = [0.14, 0.26, 0.12, 0.18, 0.30]

    rows: list[dict[str, object]] = []
    order_seq = 1

    for m_idx in range(n_members):
        member_hash = anonymize_identifier(f"LIFECYCLE_SYNTH_USER_{m_idx:05d}")
        c_idx = m_idx % len(cohort_months)
        persona = str(rng.choice(personas, p=persona_probs))
        city_tier = str(rng.choice(["Tier1", "NewTier1", "Tier2", "Tier3"]))

        # Always generate acquisition month (Period 0) purchase(s)
        for p_offset in range(len(cohort_months) - c_idx):
            active_month = cohort_months[c_idx + p_offset]
            if p_offset == 0:
                is_active = True
            elif persona == "champion":
                is_active = bool(rng.random() < (0.88 * (0.94**p_offset)))
            elif persona == "loyal":
                is_active = bool(rng.random() < (0.68 * (0.88**p_offset)))
            elif persona == "at_risk_hv":
                # High spend early, then churns after period 1 -> classic At-Risk High Value
                is_active = p_offset <= 1 and bool(rng.random() < 0.75)
            elif persona == "subsidy_hunter":
                is_active = bool(rng.random() < (0.35 * (0.70**p_offset)))
            else:
                is_active = bool(rng.random() < (0.42 * (0.78**p_offset)))

            if not is_active:
                continue

            if persona == "champion":
                n_orders = int(rng.integers(3, 6))
                base_gross = float(rng.uniform(42.0, 95.0))
                disc = float(rng.uniform(0.05, 0.15))
            elif persona == "at_risk_hv":
                n_orders = int(rng.integers(2, 5))
                base_gross = float(rng.uniform(48.0, 88.0))
                disc = float(rng.uniform(0.05, 0.18))
            elif persona == "loyal":
                n_orders = int(rng.integers(2, 4))
                base_gross = float(rng.uniform(24.0, 48.0))
                disc = float(rng.uniform(0.10, 0.25))
            elif persona == "subsidy_hunter":
                n_orders = 1
                base_gross = float(rng.uniform(16.0, 22.0))
                disc = float(rng.uniform(0.42, 0.55))
            else:
                n_orders = int(rng.integers(1, 3))
                base_gross = float(rng.uniform(18.0, 32.0))
                disc = float(rng.uniform(0.12, 0.30))

            for _ in range(n_orders):
                day = int(rng.integers(1, 29))
                gross_amt = round(base_gross * float(rng.uniform(0.85, 1.15)), 2)
                net_amt = round(gross_amt * (1.0 - disc), 2)
                rows.append(
                    {
                        "order_id": f"LCY-2026-{order_seq:06d}",
                        "member_id_sha256": member_hash,
                        "city_tier": city_tier,
                        "sku_category": str(
                            rng.choice(
                                ["Signature_Coffee", "Tea_Beverage", "Bakery_Food", "Merchandise"],
                                p=[0.48, 0.27, 0.18, 0.07],
                            )
                        ),
                        "order_date": f"{active_month}-{day:02d}",
                        "gross_amount": gross_amt,
                        "net_amount": net_amt,
                    }
                )
                order_seq += 1

    df_lcy = pd.DataFrame(rows)
    provenance = build_provenance_record(
        df_lcy,
        dataset_id="SYNTH_CUSTOMER_LIFECYCLE_V3",
        industry_domain="全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)",
        source_description="覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据）",
        time_span="2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window)",
        acquisition_method="ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)",
    )
    return df_lcy, provenance
