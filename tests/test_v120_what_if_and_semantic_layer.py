"""Automated tests for v1.2.0: Enterprise Semantic Metric Layer & Multi-Turn What-If Engine."""

import pandas as pd
import pytest

from ba_agent import __version__
from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.what_if_simulator import (
    StatefulWhatIfSession,
    WhatIfLeverSpec,
    generate_channel_pnl_benchmark,
    parse_what_if_instruction,
    simulate_what_if_dataframe,
)
from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.semantic.metric_layer import SemanticLayerError, SemanticMetricLayer


def test_tc_wi_044_semantic_layer_aliases_sql_guardrails() -> None:
    """TC-WI-044: YAML semantic layer resolves CN/EN aliases, compiles safe SQL, and catches violations."""
    layer = SemanticMetricLayer()
    assert layer.version == "1.2.0"
    assert len(layer.list_metrics()) >= 14
    assert layer.resolve_metric("毛GMV").metric_id == "gross_gmv"
    assert layer.resolve_metric("券后实收").metric_id == "net_revenue"
    assert layer.resolve_metric("NDR").metric_id == "ndr_pct"
    assert layer.resolve_metric("门店经营利润").metric_id == "store_operating_profit"

    df, prov = generate_channel_pnl_benchmark(seed=42)
    assert prov.dataset_id == "SYNTH_CHANNEL_PNL_V12"
    assert prov.row_count == 120 and prov.column_count == 11 and prov.pii_scan_passed is True

    ev = layer.evaluate_metrics(
        df,
        ["毛GMV", "券后实收", "effective_subsidy_rate_pct", "net_roas", "store_operating_profit"],
        table_name="channel_pnl",
        group_by=["channel"],
    )
    assert ev.guardrails_passed is True
    assert len(ev.grouped_rows) == 10
    assert ev.overall_values["gross_gmv"] > ev.overall_values["net_revenue"] > 0

    # Verify glossary export contains canonical formulas
    glossary = layer.export_prompt_glossary(["gross_gmv", "net_roas"])
    assert "gross_gmv" in glossary and "net_roas" in glossary

    # Verify SQL injection token is blocked
    with pytest.raises(SemanticLayerError):
        layer.compile_duckdb_sql(["gross_gmv"], table_name="channel_pnl", where="1=1; DROP TABLE x")

    # Verify circular dependency is rejected
    bad_yaml = """
version: "1.0"
metrics:
  - metric_id: "a"
    display_name: "A"
    formula_sql: "{{b}} + 1"
    formula_expr: "b + 1"
    dependencies: ["b"]
    unit: "RMB"
  - metric_id: "b"
    display_name: "B"
    formula_sql: "{{a}} + 1"
    formula_expr: "a + 1"
    dependencies: ["a"]
    unit: "RMB"
"""
    with pytest.raises(SemanticLayerError, match="Circular"):
        SemanticMetricLayer.from_yaml_text(bad_yaml)

    # Verify guardrail detects net_revenue > gross_gmv
    bad_df = pd.DataFrame({"gross_amount": [100.0], "net_amount": [150.0]})
    bad_ev = layer.evaluate_metrics(bad_df, ["gross_gmv", "net_revenue"], table_name="bad_rev")
    assert bad_ev.guardrails_passed is False
    assert any("exceeds" in v for v in bad_ev.guardrail_violations)


def test_tc_wi_045_nl_what_if_parsing_elasticity_and_bridge_closure() -> None:
    """TC-WI-045: Natural-language parsing, elasticity-aware volume response & profit bridge closure."""
    instruction = "如果砍掉末位 20% 低效渠道并将客单价上调 4%，同时假设价格弹性为 -0.5，净利增加多少？"
    levers = parse_what_if_instruction(instruction)
    assert levers.drop_bottom_n_pct_groups == 20.0
    assert levers.drop_group_col == "channel"
    assert levers.asp_delta_pct == 4.0
    assert levers.price_elasticity == -0.5

    df, _ = generate_channel_pnl_benchmark(seed=42)
    layer = SemanticMetricLayer()
    res, _ = simulate_what_if_dataframe(df, levers, semantic_layer=layer, instruction=instruction)

    assert set(res.dropped_groups) == {"SMS_Blast_Legacy", "Display_Banner_Cold"}
    assert res.elasticity_volume_impact_pct < 0.0  # negative elasticity reduces volume on price hike
    assert res.deltas["net_profit"] > 0.0
    assert res.profit_bridge_closure_ok is True
    reconstructed = res.baseline_metrics["net_profit"] + sum(res.profit_bridge.values())
    assert abs(reconstructed - res.scenario_metrics["net_profit"]) <= 0.01
    assert res.guardrail_violations == ()


def test_tc_wi_046_stateful_multiturn_stacking_undo_branch_and_reset() -> None:
    """TC-WI-046: StatefulWhatIfSession supports cumulative turns, undo, branching, sensitivity & reset."""
    df, _ = generate_channel_pnl_benchmark(seed=42)
    layer = SemanticMetricLayer()
    with StatefulWhatIfSession(df, dataset_id="SYNTH_CHANNEL_PNL_V12", semantic_layer=layer) as sess:
        t1 = sess.ask("砍掉末位 20% 低效渠道", scenario_name="plan_a_prune")
        t2 = sess.ask("再将固定成本下调 10% 并把退货率降低 2 个百分点", scenario_name="plan_a_plus_cost")
        assert t2.parent_scenario == "plan_a_prune"
        assert t2.cumulative_levers.drop_bottom_n_pct_groups == 20.0
        assert t2.cumulative_levers.fixed_cost_delta_pct == -10.0
        assert t2.cumulative_levers.return_rate_delta_pct_pts == -2.0
        assert t2.scenario_metrics["net_profit"] > t1.scenario_metrics["net_profit"]

        # Persistent sandbox holds both baseline_df and current_df
        chk = sess.sandbox.execute("int(len(baseline_df)), int(len(current_df))")
        assert chk.success and chk.result_repr == "(120, 96)"

        # Undo reverts to Turn 1
        prev_name, prev_metrics = sess.undo()
        assert prev_name == "plan_a_prune"
        assert abs(prev_metrics["net_profit"] - t1.scenario_metrics["net_profit"]) <= 0.01

        # Branch from baseline for alternative Plan B
        sess.branch_from("baseline")
        t_b = sess.apply_levers(
            WhatIfLeverSpec(asp_delta_pct=6.0, marketing_spend_delta_pct=-15.0),
            scenario_name="plan_b_price_only",
        )
        assert t_b.parent_scenario == "baseline"

        cmp_df = sess.compare_scenarios()
        assert set(cmp_df["scenario_name"]) >= {"baseline", "plan_a_prune", "plan_a_plus_cost", "plan_b_price_only"}

        tornado = sess.run_one_way_sensitivity(swing_pct=5.0)
        assert len(tornado) == 5
        assert tornado["spread"].iloc[0] >= tornado["spread"].iloc[-1] > 0

        # Reset matches baseline exactly
        rst = sess.ask("回到基线")
        assert rst.deltas["net_profit"] == 0.0
        assert rst.scenario_metrics["active_rows"] == 120.0


def test_tc_wi_047_code_act_e2e_what_if_and_pii_hard_block() -> None:
    """TC-WI-047: CodeActBusinessAgent routes What-If queries end-to-end and blocks unmasked PII."""
    df, prov = generate_channel_pnl_benchmark(seed=42)
    agent = CodeActBusinessAgent()
    res = agent.analyze(
        question="做一次What-If反事实沙盘模拟：如果砍掉末位 20% 低效渠道并将客单价上调 4%，假设价格弹性为 -0.5，按企业指标口径净利变化多少？",
        tables=[
            TableInputSpec(
                table_name="channel_pnl",
                source=df,
                industry_domain=prov.industry_domain,
                source_category=prov.source_category,
                source_description=prov.source_description,
                time_span=prov.time_span,
                acquisition_method=prov.acquisition_method,
            )
        ],
    )
    assert res.version == __version__
    assert res.plan.industry_domain == "what_if_semantic_simulation"
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert res.computed_metrics["dropped_group_count"] == 2
    assert res.computed_metrics["profit_bridge_closure_ok"] == 1
    assert res.computed_metrics["delta_net_profit"] > 0

    pii_df = pd.DataFrame(
        {
            "phone": ["13800138000"],
            "units": [10.0],
            "gross_amount": [100.0],
            "net_amount": [90.0],
            "cogs": [40.0],
            "marketing_spend": [10.0],
            "fixed_cost": [20.0],
        }
    )
    with pytest.raises(PIIComplianceError):
        SemanticMetricLayer().evaluate_metrics(pii_df, ["gross_gmv"], table_name="pii_tbl")
    with pytest.raises(PIIComplianceError):
        StatefulWhatIfSession(pii_df, dataset_id="pii_tbl")
