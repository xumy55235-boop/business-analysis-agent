"""Chain-retail & freshly-made beverage domain metrics (Luckin Coffee benchmark model)."""

import math
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class StoreUnitEconomicsReport:
    """Single-store monthly P&L, break-even cup volume, and Capex payback summary."""

    operating_days: int
    daily_cups: float
    monthly_cups: float
    list_price_asp: float
    net_realized_asp: float
    coupon_subsidy_rate: float
    monthly_gross_gmv: float
    monthly_net_revenue: float
    monthly_cogs: float
    monthly_gross_profit: float
    gross_margin_pct: float
    monthly_fixed_costs: float
    monthly_operating_profit: float
    store_operating_margin_pct: float
    daily_breakeven_cups: float
    capex_payback_months: float | None


def compute_store_unit_economics(
    *,
    daily_cups: float,
    operating_days: int,
    list_price_asp: float,
    net_realized_asp: float,
    unit_cogs_per_cup: float,
    unit_packaging_delivery_cost: float,
    monthly_rent: float,
    monthly_labor: float,
    monthly_utilities_depreciation: float,
    initial_capex: float,
) -> StoreUnitEconomicsReport:
    """Deterministically calculate store-level P&L and unit economics."""
    if daily_cups <= 0 or operating_days <= 0:
        raise ValueError("daily_cups and operating_days must be positive.")
    if list_price_asp <= 0 or net_realized_asp <= 0:
        raise ValueError("ASP values must be positive.")

    monthly_cups = daily_cups * operating_days
    monthly_gross_gmv = monthly_cups * list_price_asp
    monthly_net_revenue = monthly_cups * net_realized_asp
    coupon_subsidy_rate = 1.0 - (net_realized_asp / list_price_asp)

    unit_variable_cost = unit_cogs_per_cup + unit_packaging_delivery_cost
    monthly_cogs = monthly_cups * unit_variable_cost
    monthly_gross_profit = monthly_net_revenue - monthly_cogs
    gross_margin_pct = (monthly_gross_profit / monthly_net_revenue) * 100.0

    monthly_fixed_costs = monthly_rent + monthly_labor + monthly_utilities_depreciation
    monthly_operating_profit = monthly_gross_profit - monthly_fixed_costs
    store_operating_margin_pct = (monthly_operating_profit / monthly_net_revenue) * 100.0

    unit_contribution_margin = net_realized_asp - unit_variable_cost
    if unit_contribution_margin <= 0:
        daily_breakeven_cups = math.inf
    else:
        daily_breakeven_cups = (monthly_fixed_costs / unit_contribution_margin) / operating_days

    capex_payback_months: float | None
    if monthly_operating_profit > 0:
        capex_payback_months = round(initial_capex / monthly_operating_profit, 2)
    else:
        capex_payback_months = None

    return StoreUnitEconomicsReport(
        operating_days=operating_days,
        daily_cups=round(daily_cups, 2),
        monthly_cups=round(monthly_cups, 2),
        list_price_asp=round(list_price_asp, 2),
        net_realized_asp=round(net_realized_asp, 2),
        coupon_subsidy_rate=round(coupon_subsidy_rate * 100.0, 2),
        monthly_gross_gmv=round(monthly_gross_gmv, 2),
        monthly_net_revenue=round(monthly_net_revenue, 2),
        monthly_cogs=round(monthly_cogs, 2),
        monthly_gross_profit=round(monthly_gross_profit, 2),
        gross_margin_pct=round(gross_margin_pct, 2),
        monthly_fixed_costs=round(monthly_fixed_costs, 2),
        monthly_operating_profit=round(monthly_operating_profit, 2),
        store_operating_margin_pct=round(store_operating_margin_pct, 2),
        daily_breakeven_cups=round(daily_breakeven_cups, 2),
        capex_payback_months=capex_payback_months,
    )


def compute_sssg_decomposition(
    df_stores: pd.DataFrame,
    *,
    min_tenure_months: int = 12,
) -> dict[str, float | int]:
    """Compute Same-Store Sales Growth (SSSG) with Volume vs ASP attribution.

    Expected DataFrame columns:
        store_id, tenure_months, cups_prev, net_rev_prev, cups_curr, net_rev_curr
    """
    required_cols = {
        "store_id",
        "tenure_months",
        "cups_prev",
        "net_rev_prev",
        "cups_curr",
        "net_rev_curr",
    }
    missing = required_cols - set(df_stores.columns)
    if missing:
        raise ValueError(f"Missing required columns for SSSG: {sorted(missing)}")

    mature = df_stores[df_stores["tenure_months"] >= min_tenure_months].copy()
    new_stores = df_stores[df_stores["tenure_months"] < min_tenure_months].copy()

    if mature.empty:
        raise ValueError("No mature stores satisfy the min_tenure_months threshold.")

    rev_prev = float(mature["net_rev_prev"].sum())
    rev_curr = float(mature["net_rev_curr"].sum())
    cups_prev = float(mature["cups_prev"].sum())
    cups_curr = float(mature["cups_curr"].sum())

    asp_prev = rev_prev / cups_prev
    asp_curr = rev_curr / cups_curr

    sssg_pct = ((rev_curr - rev_prev) / rev_prev) * 100.0
    volume_growth_pct = ((cups_curr - cups_prev) / cups_prev) * 100.0
    asp_growth_pct = ((asp_curr - asp_prev) / asp_prev) * 100.0

    sssg_r = round(sssg_pct, 2)
    vol_r = round(volume_growth_pct, 2)
    asp_r = round(asp_growth_pct, 2)
    interaction_r = round(sssg_r - vol_r - asp_r, 2)

    return {
        "mature_store_count": len(mature),
        "new_store_count": len(new_stores),
        "mature_rev_prev": round(rev_prev, 2),
        "mature_rev_curr": round(rev_curr, 2),
        "new_store_rev_curr": round(float(new_stores["net_rev_curr"].sum()), 2),
        "sssg_pct": sssg_r,
        "volume_contribution_pct": vol_r,
        "asp_contribution_pct": asp_r,
        "interaction_pct": interaction_r,
    }
