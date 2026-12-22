"""Automated tests for v1.5.0: 10-Chart Plotly Engine & 3-Sigma/IsolationForest Anomaly Radar."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ba_agent import __version__
from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.anomaly_radar import (
    generate_store_anomaly_radar_benchmark,
    run_anomaly_radar,
)
from ba_agent.analytics.customer_lifecycle import (
    compute_cohort_retention_and_ltv,
    compute_rfm_segmentation,
    generate_customer_lifecycle_benchmark,
)
from ba_agent.analytics.what_if_simulator import (
    StatefulWhatIfSession,
    generate_channel_pnl_benchmark,
)
from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.viz.plotly_engine import (
    SUPPORTED_CHART_TYPES,
    auto_generate_executive_charts,
    build_cohort_retention_heatmap,
    build_conversion_funnel_chart,
    build_dupont_treemap_chart,
    build_forecast_confidence_band_chart,
    build_monte_carlo_histogram_chart,
    build_rfm_bubble_quadrant_chart,
    build_sensitivity_tornado_chart,
    build_shap_attribution_bar_chart,
    build_store_competition_scatter_chart,
    build_waterfall_attribution_chart,
    recommend_chart_types,
    save_chart_html,
)


def test_tc_viz_048_all_10_plotly_executive_charts_json_and_html(tmp_path: Path) -> None:
    """TC-VIZ-048: Verify all 10 executive Plotly chart types build valid JSON, insights & HTML."""
    assert len(SUPPORTED_CHART_TYPES) == 10

    df_lcy, _ = generate_customer_lifecycle_benchmark(seed=42)
    cohort_rep = compute_cohort_retention_and_ltv(df_lcy)
    rfm_rep = compute_rfm_segmentation(df_lcy)

    df_pnl, _ = generate_channel_pnl_benchmark(seed=42)
    with StatefulWhatIfSession(df_pnl) as sess:
        t1 = sess.ask("砍掉末位 20% 低效渠道并将客单价上调 4%，假设价格弹性为 -0.5")
        tornado_df = sess.run_one_way_sensitivity(swing_pct=5.0)

    df_stores, _, _ = generate_store_anomaly_radar_benchmark(seed=42)

    forecast_df = pd.DataFrame(
        {
            "date": pd.date_range("2026-12-01", periods=14, freq="D").astype(str),
            "yhat": np.linspace(480.0, 540.0, 14),
            "ci80_low": np.linspace(450.0, 505.0, 14),
            "ci80_high": np.linspace(510.0, 575.0, 14),
            "ci95_low": np.linspace(430.0, 485.0, 14),
            "ci95_high": np.linspace(530.0, 595.0, 14),
        }
    )
    shap_df = pd.DataFrame(
        {
            "feature": ["promo_discount_pct", "rain_mm", "is_weekend", "lag_7d_cups"],
            "mean_abs_shap": [28.5, 19.2, 14.1, 11.4],
            "mean_signed_shap": [26.4, -18.7, 13.5, 9.8],
        }
    )
    rng = np.random.default_rng(42)
    mc_samples = rng.normal(1_500_000.0, 650_000.0, size=2000)

    charts = [
        build_waterfall_attribution_chart(
            t1.baseline_metrics["net_profit"],
            t1.profit_bridge,
            t1.scenario_metrics["net_profit"],
        ),
        build_conversion_funnel_chart(
            ["曝光", "点击", "下单", "净成交"],
            [500_000, 45_000, 4_200, 3_680],
        ),
        build_cohort_retention_heatmap(cohort_rep.retention_matrix),
        build_rfm_bubble_quadrant_chart(rfm_rep.segment_summary),
        build_dupont_treemap_chart(
            {
                "roe_pct": 22.4,
                "roa_pct": 11.2,
                "net_margin_pct": 14.0,
                "ebit_margin_pct": 19.5,
                "tax_burden": 0.78,
                "interest_burden": 0.92,
                "asset_turnover": 0.80,
                "equity_multiplier": 2.0,
            }
        ),
        build_forecast_confidence_band_chart(forecast_df),
        build_monte_carlo_histogram_chart(mc_samples),
        build_shap_attribution_bar_chart(shap_df),
        build_sensitivity_tornado_chart(tornado_df),
        build_store_competition_scatter_chart(df_stores),
    ]

    produced_types = {c.chart_type for c in charts}
    assert produced_types == set(SUPPORTED_CHART_TYPES)

    for ch in charts:
        parsed = json.loads(ch.figure_json)
        assert "data" in parsed and "layout" in parsed
        assert ch.trace_count >= 1
        assert len(ch.insights) >= 1

    saved_html = save_chart_html(charts[0], tmp_path / "waterfall.html")
    assert saved_html.exists() and "plotly" in saved_html.read_text(encoding="utf-8").lower()


def test_tc_viz_049_dual_engine_anomaly_radar_recall_and_health() -> None:
    """TC-VIZ-049: 3-Sigma + Isolation Forest radar catches univariate & multivariate store anomalies."""
    df_stores, prov, gt = generate_store_anomaly_radar_benchmark(seed=42)
    assert prov.dataset_id == "SYNTH_STORE_RADAR_V15"
    assert prov.row_count == 180 and prov.column_count == 10 and prov.pii_scan_passed is True

    rep = run_anomaly_radar(df_stores, dataset_id=prov.dataset_id, z_threshold=3.0, contamination=0.05)
    assert rep.total_rows == 180
    assert rep.sigma_flagged_count >= 3
    assert rep.iforest_flagged_count >= 6
    assert rep.both_flagged_count >= 3
    assert 0.0 < rep.health_score < 100.0

    caught_ids = {a.entity_label for a in rep.alerts}
    injected = set(gt["all_injected_store_ids"])
    recalled = caught_ids & injected
    assert len(recalled) >= 5, f"Expected >=5/6 injected anomalies caught, got {recalled}"
    assert any(a.severity == "CRITICAL" for a in rep.alerts)
    assert not rep.column_stats_df.empty


def test_tc_viz_050_auto_chart_recommender_and_pii_block() -> None:
    """TC-VIZ-050: Auto chart recommender picks matching charts and enforces Zero-PII gate."""
    df_stores, _, _ = generate_store_anomaly_radar_benchmark(seed=42)
    recs = recommend_chart_types("生成门店竞争散点图并做异常巡检", df_stores)
    assert "store_scatter" in recs
    charts = auto_generate_executive_charts(df_stores, question="门店竞争散点图可视化")
    assert len(charts) >= 1 and charts[0].chart_type == "store_scatter"

    df_pnl, _ = generate_channel_pnl_benchmark(seed=42)
    wf_charts = auto_generate_executive_charts(df_pnl, question="生成全盘经营瀑布图归因拆解")
    assert any(c.chart_type == "waterfall_attribution" for c in wf_charts)

    bad_df = pd.DataFrame(
        {
            "store_id": [f"S{i}" for i in range(12)],
            "phone": [f"138001380{i:02d}" for i in range(12)],
            "daily_cups": [400.0 + i for i in range(12)],
            "store_op_profit": [20000.0 + i * 100 for i in range(12)],
        }
    )
    with pytest.raises(PIIComplianceError):
        auto_generate_executive_charts(bad_df, question="门店散点图")
    with pytest.raises(PIIComplianceError):
        run_anomaly_radar(bad_df, dataset_id="bad_stores")


def test_tc_viz_051_code_act_e2e_visual_anomaly_radar() -> None:
    """TC-VIZ-051: CodeActBusinessAgent executes end-to-end anomaly radar + Plotly chart pipeline."""
    df_stores, prov, _ = generate_store_anomaly_radar_benchmark(seed=42)
    agent = CodeActBusinessAgent()
    res = agent.analyze(
        question="使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图Plotly可视化图表",
        tables=[
            TableInputSpec(
                table_name="store_kpi_radar",
                source=df_stores,
                industry_domain=prov.industry_domain,
                source_category=prov.source_category,
                source_description=prov.source_description,
                time_span=prov.time_span,
                acquisition_method=prov.acquisition_method,
            )
        ],
    )
    assert res.version == __version__
    assert res.plan.industry_domain == "visual_anomaly_radar"
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert res.computed_metrics["radar_total_rows"] == 180
    assert res.computed_metrics["radar_critical_both_flagged"] >= 3
    assert res.computed_metrics["generated_chart_count"] >= 1
    assert "store_scatter" in str(res.computed_metrics["generated_chart_types"])
