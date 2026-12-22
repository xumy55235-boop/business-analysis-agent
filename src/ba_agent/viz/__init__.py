"""Executive Plotly Visualization Engine package (v1.5.0)."""

from ba_agent.viz.plotly_engine import (
    SUPPORTED_CHART_TYPES,
    ChartArtifact,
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

__all__ = [
    "SUPPORTED_CHART_TYPES",
    "ChartArtifact",
    "auto_generate_executive_charts",
    "build_cohort_retention_heatmap",
    "build_conversion_funnel_chart",
    "build_dupont_treemap_chart",
    "build_forecast_confidence_band_chart",
    "build_monte_carlo_histogram_chart",
    "build_rfm_bubble_quadrant_chart",
    "build_sensitivity_tornado_chart",
    "build_shap_attribution_bar_chart",
    "build_store_competition_scatter_chart",
    "build_waterfall_attribution_chart",
    "recommend_chart_types",
    "save_chart_html",
]
