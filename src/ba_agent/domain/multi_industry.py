"""Expanded Five-Industry Business Analysis Operators & Synthetic Benchmark Generators.

Covers:
1. Chain Retail, F&B & FMCG (re-exported from chain_retail.py + multi-store synthetic dataset)
2. E-Commerce & Omnichannel Growth (Funnel, Return-Adjusted Net ROAS, Channel Contribution)
3. SaaS, TMT & Subscription Economy (ARR Waterfall, NDR/GDR, Rule of 40, Magic Number)
4. Manufacturing, Supply Chain & B2B (CVP Break-Even, Safety Margin, DIO/DSO/DPO/CCC)
5. Corporate Finance & Strategic Investment (DCF, Gordon Terminal Value, NPV Valuation)
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ba_agent.compliance.privacy_guard import DataProvenanceRecord, build_provenance_record
from ba_agent.domain.chain_retail import (
    StoreUnitEconomicsReport,
    compute_sssg_decomposition,
    compute_store_unit_economics,
)

__all__ = [
    "DCFValuationReport",
    "ManufacturingCVPReport",
    "SaaSMetricsReport",
    "StoreUnitEconomicsReport",
    "compute_dcf_valuation",
    "compute_ecommerce_channel_metrics",
    "compute_manufacturing_cvp_and_ccc",
    "compute_saas_arr_metrics",
    "compute_sssg_decomposition",
    "compute_store_unit_economics",
    "generate_all_synthetic_benchmarks",
]


@dataclass(frozen=True)
class SaaSMetricsReport:
    """SaaS ARR waterfall, retention, and capital efficiency metrics."""

    starting_arr: float
    ending_arr: float
    net_new_arr: float
    ndr_pct: float
    gdr_pct: float
    rule_of_40_score: float
    magic_number: float


@dataclass(frozen=True)
class ManufacturingCVPReport:
    """Manufacturing Cost-Volume-Profit (CVP) and Cash Conversion Cycle (CCC) report."""

    unit_contribution_margin: float
    contribution_margin_ratio_pct: float
    breakeven_units: float
    breakeven_revenue: float
    margin_of_safety_pct: float
    operating_profit: float
    dio_days: float
    dso_days: float
    dpo_days: float
    cash_conversion_cycle_days: float


@dataclass(frozen=True)
class DCFValuationReport:
    """Discounted Cash Flow (DCF) enterprise valuation and NPV summary."""

    pv_explicit_fcfs: float
    terminal_value_undiscounted: float
    pv_terminal_value: float
    enterprise_value: float
    npv: float
    terminal_value_share_pct: float


def compute_ecommerce_channel_metrics(df_channels: pd.DataFrame) -> pd.DataFrame:
    """Compute e-commerce conversion funnel, return-adjusted Net GMV, and Net ROAS."""
    required = {
        "channel",
        "impressions",
        "clicks",
        "orders",
        "gross_gmv",
        "return_rate",
        "cogs_ratio",
        "ad_spend",
    }
    missing = required - set(df_channels.columns)
    if missing:
        raise ValueError(f"Missing e-commerce columns: {sorted(missing)}")

    out = df_channels.copy()
    out["ctr_pct"] = (out["clicks"] / out["impressions"] * 100.0).round(2)
    out["cvr_pct"] = (out["orders"] / out["clicks"] * 100.0).round(2)
    out["net_revenue"] = (out["gross_gmv"] * (1.0 - out["return_rate"])).round(2)
    out["gross_roas"] = (out["gross_gmv"] / out["ad_spend"]).round(2)
    out["net_realized_roas"] = (out["net_revenue"] / out["ad_spend"]).round(2)
    out["cpa_per_order"] = (out["ad_spend"] / out["orders"]).round(2)
    out["net_contribution_profit"] = (
        out["net_revenue"] * (1.0 - out["cogs_ratio"]) - out["ad_spend"]
    ).round(2)
    return out


def compute_saas_arr_metrics(
    *,
    starting_arr: float,
    new_arr: float,
    expansion_arr: float,
    contraction_arr: float,
    churned_arr: float,
    prior_quarter_sm_spend: float,
    yoy_revenue_growth_pct: float,
    fcf_margin_pct: float,
) -> SaaSMetricsReport:
    """Compute SaaS ARR waterfall, NDR, GDR, Rule of 40, and SaaS Magic Number."""
    if starting_arr <= 0 or prior_quarter_sm_spend <= 0:
        raise ValueError("starting_arr and prior_quarter_sm_spend must be positive.")

    net_new_arr = new_arr + expansion_arr - contraction_arr - churned_arr
    ending_arr = starting_arr + net_new_arr
    ndr_pct = ((starting_arr + expansion_arr - contraction_arr - churned_arr) / starting_arr) * 100.0
    gdr_pct = ((starting_arr - contraction_arr - churned_arr) / starting_arr) * 100.0
    rule_of_40 = yoy_revenue_growth_pct + fcf_margin_pct
    magic_number = net_new_arr / prior_quarter_sm_spend

    return SaaSMetricsReport(
        starting_arr=round(starting_arr, 2),
        ending_arr=round(ending_arr, 2),
        net_new_arr=round(net_new_arr, 2),
        ndr_pct=round(ndr_pct, 2),
        gdr_pct=round(gdr_pct, 2),
        rule_of_40_score=round(rule_of_40, 2),
        magic_number=round(magic_number, 2),
    )


def compute_manufacturing_cvp_and_ccc(
    *,
    units_sold: float,
    unit_price: float,
    unit_variable_cost: float,
    fixed_overhead: float,
    avg_inventory: float,
    avg_accounts_receivable: float,
    avg_accounts_payable: float,
) -> ManufacturingCVPReport:
    """Compute manufacturing CVP break-even, safety margin, and working capital CCC."""
    unit_cm = unit_price - unit_variable_cost
    if unit_cm <= 0:
        raise ValueError("unit_price must exceed unit_variable_cost for positive contribution.")

    revenue = units_sold * unit_price
    total_variable_cost = units_sold * unit_variable_cost
    cm_ratio = (unit_cm / unit_price) * 100.0
    breakeven_units = fixed_overhead / unit_cm
    breakeven_revenue = breakeven_units * unit_price
    margin_of_safety_pct = ((units_sold - breakeven_units) / units_sold) * 100.0
    operating_profit = (units_sold * unit_cm) - fixed_overhead

    annual_cogs = total_variable_cost + (fixed_overhead * 0.6)
    dio_r = round((avg_inventory / annual_cogs) * 365.0, 2)
    dso_r = round((avg_accounts_receivable / revenue) * 365.0, 2)
    dpo_r = round((avg_accounts_payable / annual_cogs) * 365.0, 2)
    ccc_r = round(dio_r + dso_r - dpo_r, 2)

    return ManufacturingCVPReport(
        unit_contribution_margin=round(unit_cm, 2),
        contribution_margin_ratio_pct=round(cm_ratio, 2),
        breakeven_units=round(breakeven_units, 2),
        breakeven_revenue=round(breakeven_revenue, 2),
        margin_of_safety_pct=round(margin_of_safety_pct, 2),
        operating_profit=round(operating_profit, 2),
        dio_days=dio_r,
        dso_days=dso_r,
        dpo_days=dpo_r,
        cash_conversion_cycle_days=ccc_r,
    )


def compute_dcf_valuation(
    *,
    initial_investment: float,
    projected_fcfs: list[float],
    wacc: float,
    terminal_growth_rate: float,
) -> DCFValuationReport:
    """Compute DCF enterprise value, Gordon Growth terminal value, and NPV."""
    if not projected_fcfs:
        raise ValueError("projected_fcfs cannot be empty.")
    if wacc <= terminal_growth_rate:
        raise ValueError("wacc must be strictly greater than terminal_growth_rate.")

    pv_fcfs = sum(fcf / ((1.0 + wacc) ** idx) for idx, fcf in enumerate(projected_fcfs, start=1))
    n = len(projected_fcfs)
    terminal_val = (projected_fcfs[-1] * (1.0 + terminal_growth_rate)) / (wacc - terminal_growth_rate)
    pv_terminal = terminal_val / ((1.0 + wacc) ** n)
    ev = pv_fcfs + pv_terminal
    npv = ev - initial_investment
    tv_share = (pv_terminal / ev) * 100.0 if ev > 0 else 0.0

    return DCFValuationReport(
        pv_explicit_fcfs=round(pv_fcfs, 2),
        terminal_value_undiscounted=round(terminal_val, 2),
        pv_terminal_value=round(pv_terminal, 2),
        enterprise_value=round(ev, 2),
        npv=round(npv, 2),
        terminal_value_share_pct=round(tv_share, 2),
    )


def generate_all_synthetic_benchmarks(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Deterministically generate zero-PII multi-industry test datasets with provenance records."""
    rng = np.random.default_rng(seed)

    # 1. Chain Retail & F&B Stores (60 stores)
    store_ids = [f"STR-{i:04d}" for i in range(1, 61)]
    tenures = rng.integers(3, 36, size=60)
    cups_prev = np.where(tenures >= 12, rng.integers(9000, 18000, size=60), 0)
    cups_curr = np.where(
        tenures >= 12,
        (cups_prev * rng.uniform(0.95, 1.22, size=60)).astype(int),
        rng.integers(7500, 14000, size=60),
    )
    df_retail = pd.DataFrame(
        {
            "store_id": store_ids,
            "city_tier": rng.choice(["Tier1", "NewTier1", "Tier2", "Tier3"], size=60),
            "tenure_months": tenures,
            "cups_prev": cups_prev,
            "net_rev_prev": (cups_prev * rng.uniform(12.0, 14.5, size=60)).round(2),
            "cups_curr": cups_curr,
            "net_rev_curr": (cups_curr * rng.uniform(10.8, 13.5, size=60)).round(2),
        }
    )

    # 2. E-Commerce Omnichannel Ad Spend & Return Rates (6 channels)
    df_ecom = pd.DataFrame(
        [
            {"channel": "ShortVideo_Live", "impressions": 4200000, "clicks": 168000, "orders": 8400, "gross_gmv": 1680000.0, "return_rate": 0.38, "cogs_ratio": 0.45, "ad_spend": 360000.0},
            {"channel": "Search_SEM", "impressions": 1500000, "clicks": 90000, "orders": 5400, "gross_gmv": 972000.0, "return_rate": 0.12, "cogs_ratio": 0.45, "ad_spend": 180000.0},
            {"channel": "Social_KOL", "impressions": 2800000, "clicks": 112000, "orders": 4480, "gross_gmv": 896000.0, "return_rate": 0.25, "cogs_ratio": 0.45, "ad_spend": 210000.0},
            {"channel": "PrivateDomain_MiniApp", "impressions": 650000, "clicks": 97500, "orders": 9750, "gross_gmv": 1365000.0, "return_rate": 0.06, "cogs_ratio": 0.45, "ad_spend": 45000.0},
            {"channel": "Display_Feed", "impressions": 5000000, "clicks": 100000, "orders": 2500, "gross_gmv": 450000.0, "return_rate": 0.30, "cogs_ratio": 0.45, "ad_spend": 195000.0},
            {"channel": "Affiliate_CPS", "impressions": 1900000, "clicks": 76000, "orders": 3800, "gross_gmv": 608000.0, "return_rate": 0.18, "cogs_ratio": 0.45, "ad_spend": 91200.0},
        ]
    )

    # 3. SaaS Enterprise Subscription Accounts (80 anonymized enterprise accounts)
    acct_ids = [f"ENT-HASH-{i:04d}" for i in range(1, 81)]
    start_mrr = rng.uniform(2000.0, 25000.0, size=80).round(2)
    expansion = (start_mrr * rng.choice([0.0, 0.15, 0.30], p=[0.6, 0.25, 0.15], size=80)).round(2)
    churn = np.where(rng.random(size=80) < 0.07, start_mrr, 0.0).round(2)
    df_saas = pd.DataFrame(
        {
            "account_code": acct_ids,
            "plan_tier": rng.choice(["Pro", "Enterprise", "Strategic"], size=80),
            "starting_mrr": start_mrr,
            "expansion_mrr": np.where(churn > 0, 0.0, expansion),
            "churned_mrr": churn,
        }
    )

    datasets = {
        "SYNTH_RETAIL_STORES_V1": df_retail,
        "SYNTH_ECOM_CHANNELS_V1": df_ecom,
        "SYNTH_SAAS_ACCOUNTS_V1": df_saas,
    }

    provenance = [
        build_provenance_record(
            df_retail,
            dataset_id="SYNTH_RETAIL_STORES_V1",
            industry_domain="连锁新零售与现制饮品 (Chain Retail & F&B)",
            source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
            source_description="基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据）",
            time_span="2025-Q3 vs 2026-Q3 (12-Month YoY Window)",
            acquisition_method="ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)",
        ),
        build_provenance_record(
            df_ecom,
            dataset_id="SYNTH_ECOM_CHANNELS_V1",
            industry_domain="平台电商与全渠道增长 (E-Commerce & Omnichannel Growth)",
            source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
            source_description="涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细）",
            time_span="2026-11 Single Month Campaign Summary",
            acquisition_method="ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)",
        ),
        build_provenance_record(
            df_saas,
            dataset_id="SYNTH_SAAS_ACCOUNTS_V1",
            industry_domain="互联网与 SaaS 订阅经济 (SaaS & Subscription)",
            source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
            source_description="80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息）",
            time_span="2026-Q3 Subscription Cohort",
            acquisition_method="ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)",
        ),
    ]
    return datasets, provenance
