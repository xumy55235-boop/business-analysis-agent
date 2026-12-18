"""Stateful Multi-Turn What-If Counterfactual Simulation Engine (v1.2.0).

Supports:
- Natural-language Chinese/English counterfactual lever parsing (e.g.
  "如果砍掉末位 20% 低效渠道并将客单价上调 4%，同时假设价格弹性为 -0.5，净利增加多少？").
- Declarative `WhatIfLeverSpec` controls (ready for v2.3.0 interactive UI sliders).
- Elasticity-aware volume adjustment, return-rate/subsidy-rate shifts, bottom-N%
  channel/store pruning, and exact additive Profit Bridge waterfall closure.
- Persistent `StatefulWhatIfSession` backed by `StatefulCodeSandbox` with
  cumulative multi-turn stacking, undo, scenario branching, reset, comparison
  matrix, and one-way sensitivity tornado table.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field, replace
from typing import Any, Self

import numpy as np
import pandas as pd

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    build_provenance_record,
    scan_dataframe_for_pii,
)
from ba_agent.sandbox.executor import StatefulCodeSandbox
from ba_agent.semantic.metric_layer import SemanticMetricLayer


@dataclass(frozen=True)
class WhatIfLeverSpec:
    """Declarative counterfactual assumption levers."""

    asp_delta_pct: float = 0.0
    volume_delta_pct: float = 0.0
    price_elasticity: float | None = None
    drop_bottom_n_pct_groups: float = 0.0
    drop_group_col: str | None = None
    drop_group_names: tuple[str, ...] = ()
    rank_metric: str = "store_operating_profit"
    cogs_delta_pct: float = 0.0
    marketing_spend_delta_pct: float = 0.0
    fixed_cost_delta_pct: float = 0.0
    return_rate_delta_pct_pts: float = 0.0
    subsidy_rate_delta_pct_pts: float = 0.0
    reset_to_baseline: bool = False
    undo_last_turn: bool = False

    def is_noop(self) -> bool:
        return (
            not self.reset_to_baseline
            and not self.undo_last_turn
            and self.asp_delta_pct == 0.0
            and self.volume_delta_pct == 0.0
            and self.drop_bottom_n_pct_groups == 0.0
            and not self.drop_group_names
            and self.cogs_delta_pct == 0.0
            and self.marketing_spend_delta_pct == 0.0
            and self.fixed_cost_delta_pct == 0.0
            and self.return_rate_delta_pct_pts == 0.0
            and self.subsidy_rate_delta_pct_pts == 0.0
        )


@dataclass(frozen=True)
class WhatIfTurnResult:
    """Structured result of a single What-If simulation turn."""

    turn_index: int
    scenario_name: str
    parent_scenario: str
    instruction: str
    applied_levers: WhatIfLeverSpec
    cumulative_levers: WhatIfLeverSpec
    baseline_metrics: dict[str, float]
    scenario_metrics: dict[str, float]
    deltas: dict[str, float]
    delta_pcts: dict[str, float | None]
    profit_bridge: dict[str, float]
    profit_bridge_closure_ok: bool
    elasticity_volume_impact_pct: float
    dropped_groups: tuple[str, ...]
    semantic_metrics_before: dict[str, float] = field(default_factory=dict)
    semantic_metrics_after: dict[str, float] = field(default_factory=dict)
    guardrail_violations: tuple[str, ...] = ()
    summary_markdown: str = ""


def _extract_signed_pct(text: str, subject_pattern: str, *, allow_pp: bool = False) -> float | None:
    """Extract a signed percentage (or percentage points) near a subject keyword."""
    unit_pat = r"(?:%|个百分点|百分点|pp)" if allow_pp else r"(?:%|％)"
    inc_words = r"(?:上调|提高|增加|提升|涨价|增长|上涨|上升|增加到|up|increase(?:d)?|raise(?:d)?)"
    dec_words = r"(?:下调|降低|减少|压缩|削减|下降|降价|砍掉|down|decrease(?:d)?|cut|reduce(?:d)?)"

    p_inc = re.compile(
        rf"(?:{subject_pattern})[^，。；,;]*?{inc_words}[^0-9+\-]*(?:\+)?(\d+(?:\.\d+)?)\s*{unit_pat}",
        re.IGNORECASE,
    )
    p_dec = re.compile(
        rf"(?:{subject_pattern})[^，。；,;]*?{dec_words}[^0-9+\-]*(?:\+)?(\d+(?:\.\d+)?)\s*{unit_pat}",
        re.IGNORECASE,
    )
    p_sign = re.compile(
        rf"(?:{subject_pattern})[^，。；,;]*?([+\-]\d+(?:\.\d+)?)\s*{unit_pat}",
        re.IGNORECASE,
    )
    m = p_inc.search(text)
    if m:
        return float(m.group(1))
    m = p_dec.search(text)
    if m:
        return -float(m.group(1))
    m = p_sign.search(text)
    if m:
        return float(m.group(1))
    return None


def parse_what_if_instruction(instruction: str) -> WhatIfLeverSpec:
    """Parse a Chinese/English natural-language counterfactual instruction into levers."""
    text = instruction.strip()
    lower = text.lower()

    if any(k in lower for k in ("回到基线", "重置基线", "恢复基线", "reset to baseline", "reset baseline")):
        return WhatIfLeverSpec(reset_to_baseline=True)
    if any(k in lower for k in ("撤回上一轮", "撤销上一轮", "回退上一轮", "undo")):
        return WhatIfLeverSpec(undo_last_turn=True)

    # Split on clause delimiters so one verb does not bleed across unrelated clauses
    asp_pct = _extract_signed_pct(text, r"客单价|单杯实收|售价|单价|价格|asp|price")
    vol_pct = _extract_signed_pct(text, r"销量|杯量|订单量|件数|流量|volume|orders")
    cogs_pct = _extract_signed_pct(text, r"原料成本|销货成本|采购成本|变动成本|cogs")
    mkt_pct = _extract_signed_pct(text, r"投流费|广告费|营销费(?:用)?|推广费|marketing|ad[_\s]?spend")
    fix_pct = _extract_signed_pct(text, r"固定成本|租金(?:人工)?|人工成本|房租|fixed[_\s]?cost|rent")
    ret_pp = _extract_signed_pct(text, r"退货率|退款率|return[_\s]?rate", allow_pp=True)
    sub_pp = _extract_signed_pct(text, r"补贴率|折扣率|优惠率|subsidy[_\s]?rate", allow_pp=True)

    drop_pct = 0.0
    drop_col: str | None = None
    m_drop = re.search(
        r"(?:砍掉|关停|剔除|淘汰|暂停|drop|cut)[^0-9]*?(?:末位|末尾|垫底|后|bottom)\s*(\d+(?:\.\d+)?)\s*(?:%|％)",
        text,
        flags=re.IGNORECASE,
    )
    if m_drop:
        drop_pct = float(m_drop.group(1))
        if any(k in lower for k in ("门店", "store")):
            drop_col = "store_id"
        elif any(k in lower for k in ("渠道", "channel")):
            drop_col = "channel"

    elasticity: float | None = None
    m_el = re.search(
        r"(?:价格弹性|弹性|elasticity)[^0-9+\-]*([+\-]?\d+(?:\.\d+)?)",
        text,
        flags=re.IGNORECASE,
    )
    if m_el:
        elasticity = float(m_el.group(1))

    return WhatIfLeverSpec(
        asp_delta_pct=asp_pct or 0.0,
        volume_delta_pct=vol_pct or 0.0,
        price_elasticity=elasticity,
        drop_bottom_n_pct_groups=drop_pct,
        drop_group_col=drop_col,
        cogs_delta_pct=cogs_pct or 0.0,
        marketing_spend_delta_pct=mkt_pct or 0.0,
        fixed_cost_delta_pct=fix_pct or 0.0,
        return_rate_delta_pct_pts=ret_pp or 0.0,
        subsidy_rate_delta_pct_pts=sub_pp or 0.0,
    )


def _merge_levers(base: WhatIfLeverSpec, delta: WhatIfLeverSpec) -> WhatIfLeverSpec:
    """Compose a follow-up turn's levers onto cumulative prior levers."""
    if delta.reset_to_baseline:
        return WhatIfLeverSpec()
    combined_names = tuple(dict.fromkeys([*base.drop_group_names, *delta.drop_group_names]))
    return WhatIfLeverSpec(
        asp_delta_pct=round(base.asp_delta_pct + delta.asp_delta_pct, 4),
        volume_delta_pct=round(base.volume_delta_pct + delta.volume_delta_pct, 4),
        price_elasticity=(
            delta.price_elasticity if delta.price_elasticity is not None else base.price_elasticity
        ),
        drop_bottom_n_pct_groups=max(base.drop_bottom_n_pct_groups, delta.drop_bottom_n_pct_groups),
        drop_group_col=delta.drop_group_col or base.drop_group_col,
        drop_group_names=combined_names,
        rank_metric=delta.rank_metric or base.rank_metric,
        cogs_delta_pct=round(base.cogs_delta_pct + delta.cogs_delta_pct, 4),
        marketing_spend_delta_pct=round(
            base.marketing_spend_delta_pct + delta.marketing_spend_delta_pct, 4
        ),
        fixed_cost_delta_pct=round(base.fixed_cost_delta_pct + delta.fixed_cost_delta_pct, 4),
        return_rate_delta_pct_pts=round(
            base.return_rate_delta_pct_pts + delta.return_rate_delta_pct_pts, 4
        ),
        subsidy_rate_delta_pct_pts=round(
            base.subsidy_rate_delta_pct_pts + delta.subsidy_rate_delta_pct_pts, 4
        ),
    )


def _summarize_pnl(df: pd.DataFrame) -> dict[str, float]:
    units = float(df["units"].sum()) if "units" in df.columns else 0.0
    gross_gmv = float(df["gross_amount"].sum()) if "gross_amount" in df.columns else 0.0
    net_rev = float(df["net_amount"].sum()) if "net_amount" in df.columns else 0.0
    cogs = float(df["cogs"].sum()) if "cogs" in df.columns else 0.0
    mkt = float(df["marketing_spend"].sum()) if "marketing_spend" in df.columns else 0.0
    fixed = float(df["fixed_cost"].sum()) if "fixed_cost" in df.columns else 0.0
    gross_profit = net_rev - cogs
    net_profit = gross_profit - mkt - fixed
    margin_pct = (net_profit / net_rev * 100.0) if net_rev > 0 else 0.0
    net_roas = (net_rev / mkt) if mkt > 0 else 0.0
    blended_asp = (net_rev / units) if units > 0 else 0.0
    return {
        "active_rows": float(len(df)),
        "total_units": round(units, 2),
        "gross_gmv": round(gross_gmv, 2),
        "net_revenue": round(net_rev, 2),
        "total_cogs": round(cogs, 2),
        "gross_profit": round(gross_profit, 2),
        "marketing_spend": round(mkt, 2),
        "fixed_cost": round(fixed, 2),
        "net_profit": round(net_profit, 2),
        "net_profit_margin_pct": round(margin_pct, 2),
        "net_roas": round(net_roas, 2),
        "blended_asp": round(blended_asp, 2),
    }


def _normalize_pnl_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Return a float-safe copy with canonical P&L column names."""
    out = df.copy()
    alias_map = {
        "quantity": "units",
        "volume": "units",
        "gross_gmv": "gross_amount",
        "net_revenue": "net_amount",
        "ad_spend": "marketing_spend",
        "rent_cost": "fixed_cost",
    }
    for src, dst in alias_map.items():
        if src in out.columns and dst not in out.columns:
            out[dst] = out[src]
    required = ("units", "gross_amount", "net_amount", "cogs", "marketing_spend", "fixed_cost")
    missing = [c for c in required if c not in out.columns]
    if missing:
        raise ValueError(f"What-If P&L DataFrame missing required columns: {missing}")
    for c in required:
        out[c] = out[c].astype(float)
    if "return_rate" not in out.columns:
        out["return_rate"] = 0.0
    else:
        out["return_rate"] = out["return_rate"].astype(float).clip(0.0, 0.95)
    if "subsidy_rate" not in out.columns:
        out["subsidy_rate"] = np.where(
            out["gross_amount"] > 0,
            np.clip(1.0 - out["net_amount"] / out["gross_amount"], 0.0, 0.90),
            0.0,
        )
    else:
        out["subsidy_rate"] = out["subsidy_rate"].astype(float).clip(0.0, 0.90)
    return out


def _detect_group_col(df: pd.DataFrame, preferred: str | None) -> str:
    if preferred and preferred in df.columns:
        return preferred
    for candidate in ("channel", "store_id", "region", "sku", "category"):
        if candidate in df.columns:
            return candidate
    raise ValueError("Cannot prune bottom groups: no grouping column (e.g. 'channel' or 'store_id') found.")


def _apply_levers_to_df(
    base_df: pd.DataFrame,
    levers: WhatIfLeverSpec,
) -> tuple[pd.DataFrame, tuple[str, ...], float, dict[str, float]]:
    """Apply levers step-by-step and return (sim_df, dropped_groups, elasticity_vol_pct, bridge)."""
    df0 = _normalize_pnl_frame(base_df)
    p0 = _summarize_pnl(df0)["net_profit"]

    # Step 1: Group pruning (explicit names + bottom N%)
    dropped: list[str] = []
    df1 = df0.copy()
    if levers.drop_group_names:
        gcol = _detect_group_col(df1, levers.drop_group_col)
        existing = set(df1[gcol].astype(str).unique())
        for name in levers.drop_group_names:
            if name in existing and name not in dropped:
                dropped.append(name)
        df1 = df1[~df1[gcol].astype(str).isin(dropped)].copy()

    if levers.drop_bottom_n_pct_groups > 0.0:
        if not 0.0 < levers.drop_bottom_n_pct_groups < 100.0:
            raise ValueError("drop_bottom_n_pct_groups must be strictly between 0 and 100.")
        gcol = _detect_group_col(df1, levers.drop_group_col)
        grp = (
            df1.groupby(gcol, as_index=False)[["net_amount", "cogs", "marketing_spend", "fixed_cost"]]
            .sum()
        )
        grp["store_operating_profit"] = (
            grp["net_amount"] - grp["cogs"] - grp["marketing_spend"] - grp["fixed_cost"]
        )
        rank_col = (
            levers.rank_metric if levers.rank_metric in grp.columns else "store_operating_profit"
        )
        grp = grp.sort_values(rank_col, ascending=True).reset_index(drop=True)
        n_drop = max(1, math.ceil(len(grp) * (levers.drop_bottom_n_pct_groups / 100.0)))
        n_drop = min(n_drop, max(0, len(grp) - 1))
        chosen = [str(v) for v in grp[gcol].head(n_drop).tolist()]
        for name in chosen:
            if name not in dropped:
                dropped.append(name)
        df1 = df1[~df1[gcol].astype(str).isin(dropped)].copy()
    p1 = _summarize_pnl(df1)["net_profit"]

    # Step 2: Price (ASP) & subsidy-rate adjustment
    df2 = df1.copy()
    asp_mult = max(0.05, 1.0 + levers.asp_delta_pct / 100.0)
    old_sub = df2["subsidy_rate"].to_numpy(dtype=float)
    new_sub = np.clip(old_sub + levers.subsidy_rate_delta_pct_pts / 100.0, 0.0, 0.90)
    sub_ratio = np.where((1.0 - old_sub) > 1e-9, (1.0 - new_sub) / (1.0 - old_sub), 1.0)
    df2["gross_amount"] = df2["gross_amount"] * asp_mult
    df2["net_amount"] = df2["net_amount"] * asp_mult * sub_ratio
    df2["subsidy_rate"] = new_sub
    p2 = _summarize_pnl(df2)["net_profit"]

    # Step 3: Volume (explicit + price elasticity) & return-rate adjustment
    df3 = df2.copy()
    elasticity_vol_pct = 0.0
    if levers.price_elasticity is not None and levers.asp_delta_pct != 0.0:
        elasticity_vol_pct = (math.pow(asp_mult, levers.price_elasticity) - 1.0) * 100.0
    vol_mult = max(
        0.0,
        (1.0 + levers.volume_delta_pct / 100.0) * (1.0 + elasticity_vol_pct / 100.0),
    )
    old_ret = df3["return_rate"].to_numpy(dtype=float)
    new_ret = np.clip(old_ret + levers.return_rate_delta_pct_pts / 100.0, 0.0, 0.95)
    keep_ratio = np.where((1.0 - old_ret) > 1e-9, (1.0 - new_ret) / (1.0 - old_ret), 1.0)
    df3["units"] = df3["units"] * vol_mult
    df3["gross_amount"] = df3["gross_amount"] * vol_mult
    df3["net_amount"] = df3["net_amount"] * vol_mult * keep_ratio
    df3["cogs"] = df3["cogs"] * vol_mult * keep_ratio
    df3["return_rate"] = new_ret
    p3 = _summarize_pnl(df3)["net_profit"]

    # Step 4: Cost & spend levers (COGS, marketing spend, fixed cost)
    df4 = df3.copy()
    df4["cogs"] = df4["cogs"] * max(0.0, 1.0 + levers.cogs_delta_pct / 100.0)
    df4["marketing_spend"] = df4["marketing_spend"] * max(
        0.0, 1.0 + levers.marketing_spend_delta_pct / 100.0
    )
    df4["fixed_cost"] = df4["fixed_cost"] * max(0.0, 1.0 + levers.fixed_cost_delta_pct / 100.0)
    p4 = _summarize_pnl(df4)["net_profit"]

    pruning_eff = round(p1 - p0, 2)
    price_sub_eff = round(p2 - p1, 2)
    vol_ret_eff = round(p3 - p2, 2)
    cost_eff = round(p4 - p3, 2)
    # Absorb floating-point 0.01 rounding residual so bridge closes identically
    residual = round((p4 - p0) - (pruning_eff + price_sub_eff + vol_ret_eff + cost_eff), 2)
    bridge = {
        "group_pruning_impact": pruning_eff,
        "price_and_subsidy_impact": price_sub_eff,
        "volume_and_return_impact": vol_ret_eff,
        "cost_and_spend_impact": cost_eff,
        "rounding_residual": residual,
    }
    return df4, tuple(dropped), round(elasticity_vol_pct, 4), bridge


def simulate_what_if_dataframe(
    df: pd.DataFrame,
    levers: WhatIfLeverSpec,
    *,
    scenario_name: str = "What-If Scenario",
    parent_scenario: str = "baseline",
    turn_index: int = 1,
    instruction: str = "",
    cumulative_levers: WhatIfLeverSpec | None = None,
    semantic_layer: SemanticMetricLayer | None = None,
    dataset_id: str = "what_if_baseline",
) -> tuple[WhatIfTurnResult, pd.DataFrame]:
    """Run a deterministic, Zero-PII-checked What-If simulation over a P&L DataFrame."""
    scan_dataframe_for_pii(df, dataset_id=dataset_id)
    base_norm = _normalize_pnl_frame(df)
    effective_levers = cumulative_levers or levers
    sim_df, dropped, el_vol_pct, bridge = _apply_levers_to_df(base_norm, effective_levers)

    before = _summarize_pnl(base_norm)
    after = _summarize_pnl(sim_df)
    deltas = {k: round(after[k] - before[k], 2) for k in before}
    delta_pcts: dict[str, float | None] = {
        k: (round((after[k] - before[k]) / abs(before[k]) * 100.0, 2) if abs(before[k]) > 1e-9 else None)
        for k in before
    }
    closure_ok = abs((before["net_profit"] + sum(bridge.values())) - after["net_profit"]) <= 0.01

    sem_before: dict[str, float] = {}
    sem_after: dict[str, float] = {}
    violations: list[str] = []
    if semantic_layer is not None:
        target_metrics = [
            "gross_gmv",
            "net_revenue",
            "store_operating_profit",
            "net_profit_margin_pct",
            "net_roas",
        ]
        ev_b = semantic_layer.evaluate_metrics(base_norm, target_metrics, table_name="baseline_df")
        ev_a = semantic_layer.evaluate_metrics(sim_df, target_metrics, table_name="scenario_df")
        sem_before = ev_b.overall_values
        sem_after = ev_a.overall_values
        violations.extend(ev_b.guardrail_violations)
        violations.extend(ev_a.guardrail_violations)

    summary_lines = [
        f"### What-If 推演 Turn {turn_index}：`{scenario_name}`（基于 `{parent_scenario}`）",
        f"- **净利变化**：`{before['net_profit']:,.2f}` → **`{after['net_profit']:,.2f}`**（差额 `{deltas['net_profit']:+,.2f}` RMB）",
        f"- **净营收变化**：`{before['net_revenue']:,.2f}` → `{after['net_revenue']:,.2f}`（差额 `{deltas['net_revenue']:+,.2f}` RMB）",
        f"- **利润桥拆解**：裁剪低效单元 `{bridge['group_pruning_impact']:+,.2f}` | 价/补贴 `{bridge['price_and_subsidy_impact']:+,.2f}` | 量/退货 `{bridge['volume_and_return_impact']:+,.2f}` | 成本/投放 `{bridge['cost_and_spend_impact']:+,.2f}` | 闭环核验=`{'PASS' if closure_ok else 'FAIL'}`",
    ]
    if dropped:
        summary_lines.append(f"- **已淘汰低效分组**：`{', '.join(dropped)}`")
    if el_vol_pct != 0.0:
        summary_lines.append(
            f"- **价格弹性联动**：弹性系数 `{effective_levers.price_elasticity}` 引发销量自然变动 `{el_vol_pct:+.2f}%`"
        )

    result = WhatIfTurnResult(
        turn_index=turn_index,
        scenario_name=scenario_name,
        parent_scenario=parent_scenario,
        instruction=instruction,
        applied_levers=levers,
        cumulative_levers=effective_levers,
        baseline_metrics=before,
        scenario_metrics=after,
        deltas=deltas,
        delta_pcts=delta_pcts,
        profit_bridge=bridge,
        profit_bridge_closure_ok=closure_ok,
        elasticity_volume_impact_pct=el_vol_pct,
        dropped_groups=dropped,
        semantic_metrics_before=sem_before,
        semantic_metrics_after=sem_after,
        guardrail_violations=tuple(violations),
        summary_markdown="\n".join(summary_lines),
    )
    return result, sim_df


class StatefulWhatIfSession:
    """Multi-turn persistent What-If sandbox session with memory, undo & branching."""

    def __init__(
        self,
        baseline_df: pd.DataFrame,
        *,
        dataset_id: str = "what_if_baseline",
        semantic_layer: SemanticMetricLayer | None = None,
    ) -> None:
        scan_dataframe_for_pii(baseline_df, dataset_id=dataset_id)
        self.dataset_id = dataset_id
        self.baseline_df = _normalize_pnl_frame(baseline_df)
        self.semantic_layer = semantic_layer
        self.sandbox = StatefulCodeSandbox()
        self.sandbox.namespace["baseline_df"] = self.baseline_df.copy()
        self.sandbox.namespace["current_df"] = self.baseline_df.copy()
        self.sandbox.namespace["scenario_history"] = []
        self.sandbox.duckdb_conn.register("baseline_df", self.baseline_df)

        self.active_scenario: str = "baseline"
        self.active_levers: WhatIfLeverSpec = WhatIfLeverSpec()
        self.current_df: pd.DataFrame = self.baseline_df.copy()
        self.turn_history: list[WhatIfTurnResult] = []
        self._state_stack: list[tuple[str, WhatIfLeverSpec, pd.DataFrame]] = []
        self._snapshots: dict[str, tuple[WhatIfLeverSpec, pd.DataFrame]] = {
            "baseline": (WhatIfLeverSpec(), self.baseline_df.copy())
        }
        self._turn_counter = 0

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying persistent DuckDB/Python sandbox."""
        self.sandbox.close()

    def _sync_sandbox(self) -> None:
        self.sandbox.namespace["current_df"] = self.current_df.copy()
        self.sandbox.namespace["active_scenario"] = self.active_scenario
        self.sandbox.namespace["scenario_history"] = [
            {
                "turn": t.turn_index,
                "scenario": t.scenario_name,
                "net_profit": t.scenario_metrics["net_profit"],
                "delta_net_profit": t.deltas["net_profit"],
            }
            for t in self.turn_history
        ]
        self.sandbox.duckdb_conn.register("current_df", self.current_df)

    def reset_to_baseline(self, *, instruction: str = "reset_to_baseline") -> WhatIfTurnResult:
        """Reset active session state back to the unmodified baseline."""
        return self.apply_levers(
            WhatIfLeverSpec(reset_to_baseline=True),
            scenario_name="baseline",
            cumulative=False,
            instruction=instruction,
        )

    def undo(self) -> tuple[str, dict[str, float]]:
        """Revert the active session state to the immediately preceding turn."""
        if not self._state_stack:
            raise ValueError("Nothing to undo: already at initial baseline state.")
        prev_name, prev_levers, prev_df = self._state_stack.pop()
        self.active_scenario = prev_name
        self.active_levers = prev_levers
        self.current_df = prev_df.copy()
        self._sync_sandbox()
        return prev_name, _summarize_pnl(self.current_df)

    def branch_from(self, scenario_name: str) -> None:
        """Switch active context to any previously saved scenario to explore alternatives."""
        if scenario_name not in self._snapshots:
            raise KeyError(f"Unknown scenario snapshot: '{scenario_name}'.")
        self._state_stack.append((self.active_scenario, self.active_levers, self.current_df.copy()))
        levers, df_snap = self._snapshots[scenario_name]
        self.active_scenario = scenario_name
        self.active_levers = levers
        self.current_df = df_snap.copy()
        self._sync_sandbox()

    def apply_levers(
        self,
        levers: WhatIfLeverSpec,
        *,
        scenario_name: str | None = None,
        cumulative: bool = True,
        instruction: str = "",
    ) -> WhatIfTurnResult:
        """Apply a `WhatIfLeverSpec` (cumulatively or directly from baseline)."""
        parent = self.active_scenario if cumulative and not levers.reset_to_baseline else "baseline"
        self._state_stack.append((self.active_scenario, self.active_levers, self.current_df.copy()))

        if levers.reset_to_baseline:
            next_levers = WhatIfLeverSpec()
            name = "baseline"
        elif cumulative:
            next_levers = _merge_levers(self.active_levers, levers)
            name = scenario_name or f"turn_{self._turn_counter + 1}"
        else:
            next_levers = levers
            name = scenario_name or f"turn_{self._turn_counter + 1}"

        self._turn_counter += 1
        result, sim_df = simulate_what_if_dataframe(
            self.baseline_df,
            levers,
            scenario_name=name,
            parent_scenario=parent,
            turn_index=self._turn_counter,
            instruction=instruction,
            cumulative_levers=next_levers,
            semantic_layer=self.semantic_layer,
            dataset_id=self.dataset_id,
        )
        self.active_scenario = name
        self.active_levers = next_levers
        self.current_df = sim_df
        self._snapshots[name] = (next_levers, sim_df.copy())
        self.turn_history.append(result)
        self._sync_sandbox()
        return result

    def ask(
        self,
        instruction: str,
        *,
        scenario_name: str | None = None,
        cumulative: bool = True,
    ) -> WhatIfTurnResult:
        """Execute a natural-language What-If turn inside the persistent session."""
        parsed = parse_what_if_instruction(instruction)
        if parsed.undo_last_turn:
            prev_name, _ = self.undo()
            return simulate_what_if_dataframe(
                self.baseline_df,
                WhatIfLeverSpec(),
                scenario_name=prev_name,
                parent_scenario=prev_name,
                turn_index=self._turn_counter,
                instruction=instruction,
                cumulative_levers=self.active_levers,
                semantic_layer=self.semantic_layer,
                dataset_id=self.dataset_id,
            )[0]
        return self.apply_levers(
            parsed,
            scenario_name=scenario_name,
            cumulative=cumulative,
            instruction=instruction,
        )

    def compare_scenarios(self) -> pd.DataFrame:
        """Return a side-by-side comparison DataFrame of baseline and all executed turns."""
        base_m = _summarize_pnl(self.baseline_df)
        rows = [
            {
                "scenario_name": "baseline",
                "parent_scenario": "-",
                "gross_gmv": base_m["gross_gmv"],
                "net_revenue": base_m["net_revenue"],
                "net_profit": base_m["net_profit"],
                "delta_net_profit": 0.0,
                "net_profit_margin_pct": base_m["net_profit_margin_pct"],
                "net_roas": base_m["net_roas"],
            }
        ]
        for t in self.turn_history:
            if t.scenario_name == "baseline":
                continue
            rows.append(
                {
                    "scenario_name": t.scenario_name,
                    "parent_scenario": t.parent_scenario,
                    "gross_gmv": t.scenario_metrics["gross_gmv"],
                    "net_revenue": t.scenario_metrics["net_revenue"],
                    "net_profit": t.scenario_metrics["net_profit"],
                    "delta_net_profit": t.deltas["net_profit"],
                    "net_profit_margin_pct": t.scenario_metrics["net_profit_margin_pct"],
                    "net_roas": t.scenario_metrics["net_roas"],
                }
            )
        return pd.DataFrame(rows)

    def run_one_way_sensitivity(
        self,
        *,
        swing_pct: float = 5.0,
        price_elasticity: float | None = None,
    ) -> pd.DataFrame:
        """Compute one-way sensitivity tornado table around the baseline P&L."""
        levers_to_test = [
            ("asp_delta_pct", "客单价 (ASP)"),
            ("volume_delta_pct", "销量 (Units)"),
            ("cogs_delta_pct", "销货成本 (COGS)"),
            ("marketing_spend_delta_pct", "营销投放费用"),
            ("fixed_cost_delta_pct", "固定经营成本"),
        ]
        base_profit = _summarize_pnl(self.baseline_df)["net_profit"]
        rows: list[dict[str, Any]] = []
        for field_name, label in levers_to_test:
            base_spec = WhatIfLeverSpec(price_elasticity=price_elasticity)
            low_res, _ = simulate_what_if_dataframe(
                self.baseline_df,
                replace(base_spec, **{field_name: -swing_pct}),
                dataset_id=self.dataset_id,
            )
            high_res, _ = simulate_what_if_dataframe(
                self.baseline_df,
                replace(base_spec, **{field_name: swing_pct}),
                dataset_id=self.dataset_id,
            )
            low_delta = low_res.deltas["net_profit"]
            high_delta = high_res.deltas["net_profit"]
            rows.append(
                {
                    "lever": field_name,
                    "label": label,
                    "swing_pct": swing_pct,
                    "baseline_net_profit": base_profit,
                    "low_delta_profit": low_delta,
                    "high_delta_profit": high_delta,
                    "spread": round(abs(high_delta - low_delta), 2),
                }
            )
        return pd.DataFrame(rows).sort_values("spread", ascending=False).reset_index(drop=True)


def generate_channel_pnl_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Generate Zero-PII 10-channel x 12-month omnichannel P&L benchmark (SYNTH_CHANNEL_PNL_V12).

    The bottom 2 channels (`SMS_Blast_Legacy`, `Display_Banner_Cold`) are deliberately
    unprofitable so pruning the bottom 20% low-efficiency channels improves total net profit.
    """
    rng = np.random.default_rng(seed)
    channel_profiles = [
        # (channel, base_units, list_price, subsidy, ret_rate, unit_cogs, mkt_spend, fixed_cost)
        ("MiniApp_Pickup", 4200, 18.0, 0.22, 0.02, 4.1, 3200.0, 9500.0),
        ("WeCom_Private", 2600, 17.5, 0.20, 0.02, 4.0, 1800.0, 4800.0),
        ("Tmall_Flagship", 2100, 24.0, 0.18, 0.08, 6.2, 6800.0, 6200.0),
        ("Meituan_Delivery", 3100, 19.0, 0.28, 0.04, 4.8, 9200.0, 7500.0),
        ("Eleme_Delivery", 1900, 19.0, 0.30, 0.04, 4.8, 6400.0, 5200.0),
        ("JD_Pop", 1450, 25.0, 0.17, 0.07, 6.5, 5100.0, 4600.0),
        ("Douyin_Live", 2800, 20.0, 0.32, 0.12, 5.2, 11800.0, 6500.0),
        ("Xiaohongshu_Ads", 1200, 22.0, 0.22, 0.09, 5.6, 7900.0, 4200.0),
        # Bottom 2 deliberately loss-making legacy/cold channels
        ("SMS_Blast_Legacy", 900, 16.0, 0.35, 0.06, 4.6, 6800.0, 3800.0),
        ("Display_Banner_Cold", 800, 18.0, 0.34, 0.11, 5.0, 8900.0, 4500.0),
    ]
    rows: list[dict[str, Any]] = []
    for month_idx in range(1, 13):
        month_str = f"2026-{month_idx:02d}"
        seasonality = 1.0 + 0.12 * math.sin((month_idx - 3) * math.pi / 6.0)
        for ch, b_units, l_price, sub, ret, u_cogs, mkt, fix in channel_profiles:
            noise = float(rng.normal(1.0, 0.03))
            units = round(max(100.0, b_units * seasonality * noise), 2)
            gross_amt = round(units * l_price, 2)
            net_amt = round(gross_amt * (1.0 - sub) * (1.0 - ret), 2)
            cogs_amt = round(units * (1.0 - ret) * u_cogs, 2)
            mkt_amt = round(mkt * (0.95 + 0.1 * seasonality), 2)
            rows.append(
                {
                    "month": month_str,
                    "channel": ch,
                    "units": units,
                    "list_price": l_price,
                    "subsidy_rate": sub,
                    "return_rate": ret,
                    "gross_amount": gross_amt,
                    "net_amount": net_amt,
                    "cogs": cogs_amt,
                    "marketing_spend": mkt_amt,
                    "fixed_cost": fix,
                }
            )
    df = pd.DataFrame(rows)
    prov = build_provenance_record(
        df,
        dataset_id="SYNTH_CHANNEL_PNL_V12",
        industry_domain="全渠道零售与增长 (What-If 沙盘推演与指标语义层)",
        source_category="Class-S (Programmatic Synthetic Data)",
        source_description="10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层",
        time_span="2026-01 ~ 2026-12",
        acquisition_method=f"generate_channel_pnl_benchmark(seed={seed}) 程序化合成，无真实隐私字段",
    )
    return df, prov


__all__ = [
    "StatefulWhatIfSession",
    "WhatIfLeverSpec",
    "WhatIfTurnResult",
    "generate_channel_pnl_benchmark",
    "parse_what_if_instruction",
    "simulate_what_if_dataframe",
]
