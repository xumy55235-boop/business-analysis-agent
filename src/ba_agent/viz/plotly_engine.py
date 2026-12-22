"""10-Chart Executive Plotly Business Visualization Engine (v1.5.0).

Generates 10 standardized, interactive Plotly executive charts with structured
JSON/dict/HTML artifacts ready for standalone HTML dashboards (v1.8.0),
FastAPI SSE streaming (v2.0.0), Morphology A Web/Desktop canvas (v2.2.0+),
and Morphology B Flutter executive cockpit (v2.8.0+):
  1. waterfall_attribution  — 异动归因瀑布图
  2. conversion_funnel      — 转化漏斗图
  3. cohort_heatmap         — Cohort 留存热力图
  4. rfm_quadrant           — RFM 四象限气泡图
  5. dupont_treemap         — 杜邦拆解树图
  6. forecast_band          — 预测置信带曲线
  7. monte_carlo_hist       — 蒙特卡洛概率直方图
  8. shap_bar               — SHAP 归因条形图
  9. sensitivity_tornado    — 敏感性龙卷风图
 10. store_scatter          — 门店竞争散点图
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from ba_agent.compliance.privacy_guard import scan_dataframe_for_pii

SUPPORTED_CHART_TYPES: tuple[str, ...] = (
    "waterfall_attribution",
    "conversion_funnel",
    "cohort_heatmap",
    "rfm_quadrant",
    "dupont_treemap",
    "forecast_band",
    "monte_carlo_hist",
    "shap_bar",
    "sensitivity_tornado",
    "store_scatter",
)

EXECUTIVE_PALETTE = {
    "navy": "#1E3A8A",
    "sky": "#0EA5E9",
    "emerald": "#10B981",
    "amber": "#F59E0B",
    "coral": "#EF4444",
    "indigo": "#6366F1",
    "slate": "#475569",
    "muted_bg": "#F8FAFC",
    "grid": "#E2E8F0",
}


@dataclass(frozen=True)
class ChartArtifact:
    """Immutable executive Plotly chart artifact serializable to JSON or HTML."""

    chart_id: str
    chart_type: str
    title: str
    subtitle: str
    industry_domain: str
    trace_count: int
    figure_json: str
    figure_dict: dict[str, Any]
    insights: tuple[str, ...]
    theme: str = "executive_light"

    def to_html_fragment(self, *, include_plotlyjs: str | bool = "cdn") -> str:
        """Render a self-contained or CDN-backed HTML fragment from the stored figure."""
        fig = go.Figure(self.figure_dict)
        return str(fig.to_html(full_html=False, include_plotlyjs=include_plotlyjs))


def _apply_executive_layout(
    fig: go.Figure,
    *,
    title: str,
    subtitle: str,
    xaxis_title: str = "",
    yaxis_title: str = "",
    height: int = 460,
) -> go.Figure:
    title_html = f"<b>{title}</b><br><span style='font-size:12px;color:#64748B'>{subtitle}</span>"
    fig.update_layout(
        title={"text": title_html, "x": 0.02, "xanchor": "left"},
        template="plotly_white",
        font={"family": "Microsoft YaHei, PingFang SC, Inter, sans-serif", "size": 12, "color": "#0F172A"},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor=EXECUTIVE_PALETTE["muted_bg"],
        height=height,
        margin={"l": 64, "r": 36, "t": 84, "b": 56},
        hovermode="closest",
        xaxis_title=xaxis_title or None,
        yaxis_title=yaxis_title or None,
    )
    fig.update_xaxes(showgrid=True, gridcolor=EXECUTIVE_PALETTE["grid"], zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor=EXECUTIVE_PALETTE["grid"], zeroline=False)
    return fig


def _pack_artifact(
    fig: go.Figure,
    *,
    chart_id: str,
    chart_type: str,
    title: str,
    subtitle: str,
    industry_domain: str,
    insights: list[str],
) -> ChartArtifact:
    fig_dict = fig.to_dict()
    return ChartArtifact(
        chart_id=chart_id,
        chart_type=chart_type,
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        trace_count=len(fig.data),
        figure_json=str(fig.to_json()),
        figure_dict=fig_dict,
        insights=tuple(insights),
    )


def build_waterfall_attribution_chart(
    baseline_value: float,
    components: dict[str, float],
    final_value: float,
    *,
    title: str = "经营利润桥与异动归因瀑布图",
    subtitle: str = "Baseline -> 因子边际贡献 -> Target 精确闭环",
    unit: str = "RMB",
    industry_domain: str = "cross_industry",
    chart_id: str = "chart_waterfall_attribution",
) -> ChartArtifact:
    """1. Waterfall Attribution Chart (异动归因瀑布图)."""
    labels = ["基线 (Baseline)", *list(components.keys()), "目标 (Scenario)"]
    measures = ["absolute", *(["relative"] * len(components)), "total"]
    values = [float(baseline_value), *[float(v) for v in components.values()], float(final_value)]
    text_vals = [
        f"{baseline_value:,.0f}",
        *[f"{v:+,.0f}" for v in components.values()],
        f"{final_value:,.0f}",
    ]

    fig = go.Figure(
        go.Waterfall(
            name="归因瀑布",
            orientation="v",
            measure=measures,
            x=labels,
            y=values,
            text=text_vals,
            textposition="outside",
            connector={"line": {"color": "#94A3B8", "dash": "dot"}},
            increasing={"marker": {"color": EXECUTIVE_PALETTE["emerald"]}},
            decreasing={"marker": {"color": EXECUTIVE_PALETTE["coral"]}},
            totals={"marker": {"color": EXECUTIVE_PALETTE["navy"]}},
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle, yaxis_title=unit)

    delta = round(final_value - baseline_value, 2)
    top_driver = max(components.items(), key=lambda kv: abs(kv[1])) if components else ("N/A", 0.0)
    insights = [
        f"总变化量：{delta:+,.2f} {unit}（{baseline_value:,.2f} → {final_value:,.2f}）。",
        f"最大单一驱动因子：`{top_driver[0]}`（贡献 {top_driver[1]:+,.2f} {unit}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="waterfall_attribution",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_conversion_funnel_chart(
    stages: list[str],
    values: list[float],
    *,
    title: str = "全渠道营销转化漏斗图",
    subtitle: str = "各环节转化留存率与最大流失瓶颈定位",
    industry_domain: str = "ecommerce_omnichannel",
    chart_id: str = "chart_conversion_funnel",
) -> ChartArtifact:
    """2. Conversion Funnel Chart (转化漏斗图)."""
    if len(stages) != len(values) or len(stages) < 2:
        raise ValueError("stages and values must have identical length >= 2.")
    colors = [
        EXECUTIVE_PALETTE["navy"],
        EXECUTIVE_PALETTE["indigo"],
        EXECUTIVE_PALETTE["sky"],
        EXECUTIVE_PALETTE["emerald"],
        EXECUTIVE_PALETTE["amber"],
    ]
    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=[float(v) for v in values],
            textinfo="value+percent initial+percent previous",
            marker={"color": [colors[i % len(colors)] for i in range(len(stages))]},
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle)

    end_to_end = (values[-1] / values[0] * 100.0) if values[0] > 0 else 0.0
    step_rates = [
        (f"{stages[i]}→{stages[i + 1]}", (values[i + 1] / values[i] * 100.0) if values[i] > 0 else 0.0)
        for i in range(len(stages) - 1)
    ]
    bottleneck = min(step_rates, key=lambda kv: kv[1])
    insights = [
        f"端到端总转化率：{end_to_end:.2f}%（{stages[0]} {values[0]:,.0f} → {stages[-1]} {values[-1]:,.0f}）。",
        f"核心转化瓶颈：`{bottleneck[0]}` 环节转化率最低（{bottleneck[1]:.2f}%）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="conversion_funnel",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_cohort_retention_heatmap(
    retention_matrix: pd.DataFrame,
    *,
    title: str = "月度同期群 (Cohort) 留存热力图",
    subtitle: str = "纵轴为获客月份，横轴为留存月龄，颜色深浅反映留存率 (%)",
    industry_domain: str = "customer_lifecycle_growth",
    chart_id: str = "chart_cohort_heatmap",
) -> ChartArtifact:
    """3. Cohort Retention Heatmap (Cohort 留存热力图)."""
    scan_dataframe_for_pii(retention_matrix, dataset_id=chart_id)
    mat = retention_matrix.copy()
    if "cohort_month" in mat.columns:
        mat = mat.set_index("cohort_month")
    numeric_cols = [c for c in mat.columns if c not in ("cohort_size",)]
    z_df = mat[numeric_cols].apply(pd.to_numeric, errors="coerce")
    z_vals = z_df.to_numpy(dtype=float)
    text_grid = [
        [f"{v:.1f}%" if not np.isnan(v) else "" for v in row]
        for row in z_vals
    ]

    fig = go.Figure(
        go.Heatmap(
            z=z_vals,
            x=[str(c) for c in z_df.columns],
            y=[str(idx) for idx in z_df.index],
            text=text_grid,
            texttemplate="%{text}",
            colorscale="Blues",
            zmin=0,
            zmax=100,
            colorbar={"title": "留存率 (%)"},
        )
    )
    _apply_executive_layout(
        fig,
        title=title,
        subtitle=subtitle,
        xaxis_title="留存周期 (Month Offset)",
        yaxis_title="获客同期群 (Cohort)",
    )
    fig.update_yaxes(autorange="reversed")

    m1_col = next((c for c in z_df.columns if str(c).upper() in ("M1", "1", "MONTH_1")), None)
    m1_avg = float(z_df[m1_col].dropna().mean()) if m1_col is not None else float(np.nanmean(z_vals))
    insights = [
        f"共覆盖 {len(z_df)} 个获客同期群 × {len(z_df.columns)} 个观察周期。",
        f"平均次月/核心留存水平：{m1_avg:.2f}%。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="cohort_heatmap",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_rfm_bubble_quadrant_chart(
    rfm_summary: pd.DataFrame,
    *,
    title: str = "RFM 会员价值分层四象限气泡图",
    subtitle: str = "X=平均近度(天, 越小越活跃) | Y=平均频次 | 气泡大小=贡献营收",
    industry_domain: str = "customer_lifecycle_growth",
    chart_id: str = "chart_rfm_quadrant",
) -> ChartArtifact:
    """4. RFM Bubble Quadrant Chart (RFM 四象限气泡图)."""
    scan_dataframe_for_pii(rfm_summary, dataset_id=chart_id)
    df = rfm_summary.copy()
    seg_col = "segment" if "segment" in df.columns else df.columns[0]
    x_col = "avg_recency_days" if "avg_recency_days" in df.columns else "recency_days"
    y_col = "avg_frequency" if "avg_frequency" in df.columns else "frequency"
    size_col = next(
        (c for c in ("revenue_sum", "total_revenue", "avg_monetary", "monetary", "customer_count") if c in df.columns),
        df.columns[-1],
    )

    sizes = df[size_col].astype(float).clip(lower=1.0)
    max_size = float(sizes.max()) or 1.0
    marker_sizes = (sizes / max_size * 42.0 + 14.0).tolist()

    fig = go.Figure(
        go.Scatter(
            x=df[x_col].astype(float),
            y=df[y_col].astype(float),
            mode="markers+text",
            text=df[seg_col].astype(str),
            textposition="top center",
            marker={
                "size": marker_sizes,
                "color": [
                    EXECUTIVE_PALETTE["emerald"],
                    EXECUTIVE_PALETTE["sky"],
                    EXECUTIVE_PALETTE["indigo"],
                    EXECUTIVE_PALETTE["amber"],
                    EXECUTIVE_PALETTE["coral"],
                ][: len(df)]
                if len(df) <= 5
                else EXECUTIVE_PALETTE["sky"],
                "opacity": 0.85,
                "line": {"width": 1.5, "color": "#FFFFFF"},
            },
            customdata=sizes,
            hovertemplate="<b>%{text}</b><br>Recency: %{x:.1f}天<br>Frequency: %{y:.2f}次<br>Revenue: %{customdata:,.0f}<extra></extra>",
        )
    )
    med_x = float(df[x_col].astype(float).median())
    med_y = float(df[y_col].astype(float).median())
    fig.add_vline(x=med_x, line_dash="dash", line_color="#94A3B8")
    fig.add_hline(y=med_y, line_dash="dash", line_color="#94A3B8")
    _apply_executive_layout(
        fig,
        title=title,
        subtitle=subtitle,
        xaxis_title="平均最近消费间隔 (Recency Days)",
        yaxis_title="平均消费频次 (Frequency)",
    )
    top_row = df.loc[df[size_col].astype(float).idxmax()]
    insights = [
        f"共展示 {len(df)} 个 RFM 客群分层，中位分界线：Recency={med_x:.1f}天 / Frequency={med_y:.2f}次。",
        f"第一大营收贡献客群：`{top_row[seg_col]}`（贡献 {float(top_row[size_col]):,.2f} RMB）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="rfm_quadrant",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_dupont_treemap_chart(
    dupont_metrics: dict[str, float],
    *,
    title: str = "五因子杜邦 ROE 拆解树图 (DuPont Treemap)",
    subtitle: str = "ROE = 税负因子 × 利息负担 × EBIT 利润率 × 资产周转率 × 权益乘数",
    industry_domain: str = "finance_risk_rootcause",
    chart_id: str = "chart_dupont_treemap",
) -> ChartArtifact:
    """5. DuPont Decomposition Treemap (杜邦拆解树图)."""
    roe = float(dupont_metrics.get("roe_pct", 0.0))
    roa = float(dupont_metrics.get("roa_pct", 0.0))
    net_margin = float(dupont_metrics.get("net_margin_pct", 0.0))
    ebit_margin = float(dupont_metrics.get("ebit_margin_pct", 0.0))
    tax_b = float(dupont_metrics.get("tax_burden", 1.0))
    int_b = float(dupont_metrics.get("interest_burden", 1.0))
    asset_turn = float(dupont_metrics.get("asset_turnover", 1.0))
    eq_mult = float(dupont_metrics.get("equity_multiplier", 1.0))

    labels = [
        f"ROE ({roe:.2f}%)",
        f"ROA ({roa:.2f}%)",
        f"权益乘数 ({eq_mult:.2f}x)",
        f"净利率 ({net_margin:.2f}%)",
        f"总资产周转率 ({asset_turn:.2f}x)",
        f"EBIT 利润率 ({ebit_margin:.2f}%)",
        f"税负因子 ({tax_b:.3f})",
        f"利息负担 ({int_b:.3f})",
    ]
    parents = [
        "",
        labels[0],
        labels[0],
        labels[1],
        labels[1],
        labels[3],
        labels[3],
        labels[3],
    ]
    values = [
        max(abs(roe), 1.0),
        max(abs(roa), 1.0),
        max(abs(eq_mult) * 5.0, 1.0),
        max(abs(net_margin), 1.0),
        max(abs(asset_turn) * 5.0, 1.0),
        max(abs(ebit_margin), 1.0),
        max(abs(tax_b) * 5.0, 1.0),
        max(abs(int_b) * 5.0, 1.0),
    ]

    fig = go.Figure(
        go.Treemap(
            labels=labels,
            parents=parents,
            values=values,
            textinfo="label",
            marker={
                "colors": [
                    EXECUTIVE_PALETTE["navy"],
                    EXECUTIVE_PALETTE["indigo"],
                    EXECUTIVE_PALETTE["amber"],
                    EXECUTIVE_PALETTE["sky"],
                    EXECUTIVE_PALETTE["emerald"],
                    "#38BDF8",
                    "#60A5FA",
                    "#818CF8",
                ]
            },
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle)
    insights = [
        f"核心回报拆解：ROE={roe:.2f}% = ROA({roa:.2f}%) × 权益乘数({eq_mult:.2f}x)。",
        f"盈利质量拆解：净利率={net_margin:.2f}%（EBIT 利润率 {ebit_margin:.2f}% × 利息负担 {int_b:.3f} × 税负因子 {tax_b:.3f}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="dupont_treemap",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_forecast_confidence_band_chart(
    forecast_df: pd.DataFrame,
    *,
    history_df: pd.DataFrame | None = None,
    date_col: str = "date",
    history_y_col: str = "daily_cups",
    title: str = "时间序列需求预测与 80% / 95% 置信带曲线",
    subtitle: str = "深色折线为点预测，双层阴影带用于供应链安全库存缓冲测算",
    yaxis_title: str = "需求量 (Units/Cups)",
    industry_domain: str = "forecasting_ml_shap",
    chart_id: str = "chart_forecast_band",
) -> ChartArtifact:
    """6. Forecast Curve with 80% & 95% Confidence Bands (预测置信带曲线)."""
    scan_dataframe_for_pii(forecast_df, dataset_id=chart_id)
    fdf = forecast_df.copy()
    x_fc = fdf[date_col].astype(str).tolist()
    y_col = "yhat" if "yhat" in fdf.columns else "forecast"

    fig = go.Figure()
    if history_df is not None and not history_df.empty:
        scan_dataframe_for_pii(history_df, dataset_id=f"{chart_id}_history")
        fig.add_trace(
            go.Scatter(
                x=history_df[date_col].astype(str),
                y=history_df[history_y_col].astype(float),
                mode="lines",
                name="历史实际值",
                line={"color": EXECUTIVE_PALETTE["slate"], "width": 2},
            )
        )

    if {"ci95_low", "ci95_high"} <= set(fdf.columns):
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci95_high"].astype(float),
                mode="lines",
                line={"width": 0},
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci95_low"].astype(float),
                mode="lines",
                line={"width": 0},
                fill="tonexty",
                fillcolor="rgba(14, 165, 233, 0.16)",
                name="95% 置信区间",
            )
        )
    if {"ci80_low", "ci80_high"} <= set(fdf.columns):
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci80_high"].astype(float),
                mode="lines",
                line={"width": 0},
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci80_low"].astype(float),
                mode="lines",
                line={"width": 0},
                fill="tonexty",
                fillcolor="rgba(14, 165, 233, 0.30)",
                name="80% 置信区间",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=x_fc,
            y=fdf[y_col].astype(float),
            mode="lines+markers",
            name="未来点预测 (yhat)",
            line={"color": EXECUTIVE_PALETTE["navy"], "width": 2.5},
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title="日期", yaxis_title=yaxis_title)
    total_fc = float(fdf[y_col].astype(float).sum())
    insights = [
        f"未来 {len(fdf)} 期累计预测总量：{total_fc:,.1f}（期均 {total_fc / max(len(fdf), 1):,.1f}）。",
        "已同步绘制 80% / 95% 双层置信带，可直接用于安全库存备货上限测算。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="forecast_band",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_monte_carlo_histogram_chart(
    npv_samples: list[float] | np.ndarray,
    *,
    p5: float | None = None,
    p50: float | None = None,
    p95: float | None = None,
    title: str = "万次蒙特卡洛 NPV 风险概率分布直方图",
    subtitle: str = "标注盈亏平衡零线、P5 极端回撤 (VaR) 与 P50 中位数预期",
    unit: str = "RMB",
    industry_domain: str = "finance_risk_rootcause",
    chart_id: str = "chart_monte_carlo_hist",
) -> ChartArtifact:
    """7. Monte Carlo Probability Histogram (蒙特卡洛概率直方图)."""
    arr = np.asarray(npv_samples, dtype=float)
    if arr.size == 0:
        raise ValueError("npv_samples must be non-empty.")
    p5_val = float(np.percentile(arr, 5)) if p5 is None else float(p5)
    p50_val = float(np.percentile(arr, 50)) if p50 is None else float(p50)
    p95_val = float(np.percentile(arr, 95)) if p95 is None else float(p95)
    prob_pos = float(np.mean(arr > 0.0) * 100.0)

    fig = go.Figure(
        go.Histogram(
            x=arr.tolist(),
            nbinsx=45,
            name="NPV 分布",
            marker={"color": EXECUTIVE_PALETTE["sky"], "line": {"color": "#FFFFFF", "width": 0.5}},
            opacity=0.85,
        )
    )
    fig.add_vline(x=0.0, line_color=EXECUTIVE_PALETTE["coral"], line_width=2, annotation_text="盈亏平衡=0")
    fig.add_vline(x=p5_val, line_dash="dash", line_color=EXECUTIVE_PALETTE["amber"], annotation_text=f"P5={p5_val:,.0f}")
    fig.add_vline(x=p50_val, line_dash="dot", line_color=EXECUTIVE_PALETTE["navy"], annotation_text=f"P50={p50_val:,.0f}")
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title=f"模拟净现值 ({unit})", yaxis_title="频数")
    insights = [
        f"共模拟 {arr.size:,} 次情景，盈利概率 P(NPV > 0) = {prob_pos:.2f}%。",
        f"分位数边界：P5(VaR)={p5_val:,.0f} | P50={p50_val:,.0f} | P95={p95_val:,.0f} {unit}。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="monte_carlo_hist",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_shap_attribution_bar_chart(
    shap_df: pd.DataFrame,
    *,
    title: str = "LightGBM + TreeSHAP 业务驱动因子归因条形图",
    subtitle: str = "按 |SHAP| 影响力排序，绿色代表正向拉动，红色代表负向抑制",
    industry_domain: str = "forecasting_ml_shap",
    chart_id: str = "chart_shap_bar",
) -> ChartArtifact:
    """8. SHAP Attribution Horizontal Bar Chart (SHAP 归因条形图)."""
    scan_dataframe_for_pii(shap_df, dataset_id=chart_id)
    df = shap_df.copy()
    feat_col = "feature" if "feature" in df.columns else df.columns[0]
    val_col = "mean_signed_shap" if "mean_signed_shap" in df.columns else "mean_abs_shap"
    sort_col = "mean_abs_shap" if "mean_abs_shap" in df.columns else val_col
    df = df.sort_values(sort_col, ascending=True).tail(12)

    vals = df[val_col].astype(float)
    colors = [
        EXECUTIVE_PALETTE["emerald"] if v >= 0 else EXECUTIVE_PALETTE["coral"]
        for v in vals
    ]
    fig = go.Figure(
        go.Bar(
            x=vals.tolist(),
            y=df[feat_col].astype(str).tolist(),
            orientation="h",
            marker={"color": colors},
            text=[f"{v:+.3f}" for v in vals],
            textposition="outside",
        )
    )
    fig.add_vline(x=0.0, line_color="#64748B", line_width=1)
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title="SHAP 边际贡献值", yaxis_title="特征因子")
    top_feat = df.iloc[-1]
    insights = [
        f"共展示 {len(df)} 个核心驱动特征，第一影响力因子为 `{top_feat[feat_col]}`（SHAP={float(top_feat[val_col]):+.3f}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="shap_bar",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_sensitivity_tornado_chart(
    sensitivity_df: pd.DataFrame,
    *,
    title: str = "单因素经营敏感性龙卷风图 (Sensitivity Tornado)",
    subtitle: str = "展示各经营杠杆对称波动下的净利弹性跨度（顶部为最敏感因子）",
    unit: str = "RMB",
    industry_domain: str = "what_if_semantic_simulation",
    chart_id: str = "chart_sensitivity_tornado",
) -> ChartArtifact:
    """9. One-Way Sensitivity Tornado Chart (敏感性龙卷风图)."""
    scan_dataframe_for_pii(sensitivity_df, dataset_id=chart_id)
    df = sensitivity_df.sort_values("spread", ascending=True).copy()
    labels = df["label"].astype(str).tolist()
    lows = df["low_delta_profit"].astype(float).tolist()
    highs = df["high_delta_profit"].astype(float).tolist()
    swing = float(df["swing_pct"].iloc[0]) if "swing_pct" in df.columns else 5.0

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels,
            x=lows,
            orientation="h",
            name=f"杠杆下调 -{swing:.0f}%",
            marker={"color": EXECUTIVE_PALETTE["coral"]},
            text=[f"{v:+,.0f}" for v in lows],
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            y=labels,
            x=highs,
            orientation="h",
            name=f"杠杆上调 +{swing:.0f}%",
            marker={"color": EXECUTIVE_PALETTE["emerald"]},
            text=[f"{v:+,.0f}" for v in highs],
            textposition="auto",
        )
    )
    fig.update_layout(barmode="overlay")
    fig.add_vline(x=0.0, line_color="#0F172A", line_width=1.2)
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title=f"净利变动 ({unit})", yaxis_title="经营杠杆")
    top_row = df.iloc[-1]
    insights = [
        f"最敏感经营杠杆：`{top_row['label']}`（±{swing:.0f}% 波动引发净利跨度 {float(top_row['spread']):,.2f} {unit}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="sensitivity_tornado",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_store_competition_scatter_chart(
    df: pd.DataFrame,
    *,
    label_col: str = "store_id",
    x_col: str = "daily_cups",
    y_col: str = "store_op_profit",
    size_col: str | None = "net_revenue",
    group_col: str | None = "region",
    title: str = "门店/竞品竞争力四象限散点图",
    subtitle: str = "虚线为全盘均值基准：右上明星标杆、右下高量低利、左下待整顿预警",
    industry_domain: str = "chain_retail_fb",
    chart_id: str = "chart_store_scatter",
) -> ChartArtifact:
    """10. Store / Peer Competition Quadrant Scatter Chart (门店竞争散点图)."""
    scan_dataframe_for_pii(df, dataset_id=chart_id)
    plot_df = df.copy()
    x_vals = plot_df[x_col].astype(float)
    y_vals = plot_df[y_col].astype(float)

    if size_col and size_col in plot_df.columns:
        s_raw = plot_df[size_col].astype(float).clip(lower=1.0)
        s_max = float(s_raw.max()) or 1.0
        sizes = (s_raw / s_max * 22.0 + 8.0)
    else:
        sizes = pd.Series([12.0] * len(plot_df), index=plot_df.index)

    fig = go.Figure()
    palette = [
        EXECUTIVE_PALETTE["navy"],
        EXECUTIVE_PALETTE["sky"],
        EXECUTIVE_PALETTE["emerald"],
        EXECUTIVE_PALETTE["amber"],
        EXECUTIVE_PALETTE["indigo"],
        EXECUTIVE_PALETTE["coral"],
    ]
    if group_col and group_col in plot_df.columns:
        for idx, (grp_name, grp_df) in enumerate(plot_df.groupby(group_col, sort=True)):
            fig.add_trace(
                go.Scatter(
                    x=grp_df[x_col].astype(float),
                    y=grp_df[y_col].astype(float),
                    mode="markers",
                    name=str(grp_name),
                    text=grp_df[label_col].astype(str) if label_col in grp_df.columns else None,
                    marker={
                        "size": sizes.loc[grp_df.index].tolist(),
                        "color": palette[idx % len(palette)],
                        "opacity": 0.8,
                        "line": {"width": 1, "color": "#FFFFFF"},
                    },
                    hovertemplate=f"<b>%{{text}}</b> ({grp_name})<br>{x_col}: %{{x:,.2f}}<br>{y_col}: %{{y:,.2f}}<extra></extra>",
                )
            )
    else:
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=y_vals,
                mode="markers",
                name="Entities",
                text=plot_df[label_col].astype(str) if label_col in plot_df.columns else None,
                marker={"size": sizes.tolist(), "color": EXECUTIVE_PALETTE["sky"], "opacity": 0.8},
            )
        )

    mean_x = float(x_vals.mean())
    mean_y = float(y_vals.mean())
    fig.add_vline(x=mean_x, line_dash="dash", line_color="#94A3B8")
    fig.add_hline(y=mean_y, line_dash="dash", line_color="#94A3B8")
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title=x_col, yaxis_title=y_col)

    star_cnt = int(((x_vals >= mean_x) & (y_vals >= mean_y)).sum())
    watch_cnt = int(((x_vals < mean_x) & (y_vals < mean_y)).sum())
    insights = [
        f"共评估 {len(plot_df)} 个门店/主体，全盘均值基准：{x_col}={mean_x:,.1f} / {y_col}={mean_y:,.1f}。",
        f"右上明星象限 {star_cnt} 个，左下双低预警象限 {watch_cnt} 个。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="store_scatter",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def recommend_chart_types(question: str, df: pd.DataFrame) -> list[str]:
    """Automatically recommend relevant chart types from question semantics & table schema."""
    q = question.lower()
    cols = {c.lower() for c in df.columns}
    picks: list[str] = []

    if any(k in q for k in ("瀑布", "利润桥", "what-if", "归因", "拆解")):
        picks.append("waterfall_attribution")
    if any(k in q for k in ("漏斗", "转化", "ctr", "cvr")) or {"impressions", "clicks"} <= cols:
        picks.append("conversion_funnel")
    if any(k in q for k in ("留存", "cohort", "热力图", "同期群")):
        picks.append("cohort_heatmap")
    if any(k in q for k in ("rfm", "四象限", "气泡", "会员分层")) or {"avg_recency_days", "avg_frequency"} <= cols:
        picks.append("rfm_quadrant")
    if any(k in q for k in ("杜邦", "dupont", "roe")):
        picks.append("dupont_treemap")
    if any(k in q for k in ("预测", "置信", "sarimax", "时间序列")) or {"yhat", "ci95_low"} <= cols:
        picks.append("forecast_band")
    if any(k in q for k in ("蒙特卡洛", "monte carlo", "直方图", "var")):
        picks.append("monte_carlo_hist")
    if any(k in q for k in ("shap", "特征重要性", "驱动因子")) or "mean_abs_shap" in cols:
        picks.append("shap_bar")
    if any(k in q for k in ("敏感性", "龙卷风", "tornado")) or {"low_delta_profit", "high_delta_profit"} <= cols:
        picks.append("sensitivity_tornado")
    if (
        any(k in q for k in ("门店", "竞争", "散点", "异常", "巡检", "雷达", "对标"))
        or {"daily_cups", "store_op_profit"} <= cols
        or {"store_count", "roe_pct"} <= cols
    ):
        picks.append("store_scatter")

    if not picks:
        picks.append("store_scatter")
    return list(dict.fromkeys(picks))


def auto_generate_executive_charts(
    df: pd.DataFrame,
    *,
    question: str = "门店经营竞争力与异常巡检可视化",
    dataset_id: str = "viz_input",
) -> list[ChartArtifact]:
    """Automatically build matching executive Plotly charts from a compliant DataFrame."""
    scan_dataframe_for_pii(df, dataset_id=dataset_id)
    recommended = recommend_chart_types(question, df)
    cols = set(df.columns)
    artifacts: list[ChartArtifact] = []

    for ctype in recommended:
        if ctype == "store_scatter":
            if {"daily_cups", "store_op_profit"} <= cols:
                artifacts.append(
                    build_store_competition_scatter_chart(
                        df,
                        label_col="store_id" if "store_id" in cols else df.columns[0],
                        x_col="daily_cups",
                        y_col="store_op_profit",
                        size_col="net_revenue" if "net_revenue" in cols else None,
                        group_col="region" if "region" in cols else None,
                    )
                )
            elif {"store_count", "roe_pct"} <= cols:
                artifacts.append(
                    build_store_competition_scatter_chart(
                        df,
                        label_col="ticker" if "ticker" in cols else df.columns[0],
                        x_col="store_count",
                        y_col="roe_pct",
                        size_col="annual_revenue_bn" if "annual_revenue_bn" in cols else None,
                        group_col="company_archetype" if "company_archetype" in cols else None,
                        title="行业竞品门店规模 vs ROE 竞争散点图",
                    )
                )
            else:
                num_cols = [c for c in df.select_dtypes(include=[np.number]).columns]
                if len(num_cols) >= 2:
                    artifacts.append(
                        build_store_competition_scatter_chart(
                            df,
                            label_col=df.columns[0],
                            x_col=num_cols[0],
                            y_col=num_cols[1],
                            size_col=num_cols[2] if len(num_cols) >= 3 else None,
                            group_col=None,
                        )
                    )
        elif ctype == "conversion_funnel" and {"impressions", "clicks", "orders"} <= cols:
            stages = ["曝光 (Impressions)", "点击 (Clicks)", "下单 (Orders)"]
            vals = [float(df["impressions"].sum()), float(df["clicks"].sum()), float(df["orders"].sum())]
            artifacts.append(build_conversion_funnel_chart(stages, vals))
        elif ctype == "rfm_quadrant" and {"avg_recency_days", "avg_frequency"} <= cols:
            artifacts.append(build_rfm_bubble_quadrant_chart(df))
        elif ctype == "forecast_band" and {"yhat", "date"} <= cols:
            artifacts.append(build_forecast_confidence_band_chart(df))
        elif ctype == "shap_bar" and "mean_abs_shap" in cols:
            artifacts.append(build_shap_attribution_bar_chart(df))
        elif ctype == "sensitivity_tornado" and {"low_delta_profit", "high_delta_profit", "spread"} <= cols:
            artifacts.append(build_sensitivity_tornado_chart(df))
        elif ctype == "waterfall_attribution" and {"gross_amount", "net_amount", "cogs"} <= cols:
            gross = float(df["gross_amount"].sum())
            subsidy = float(df["net_amount"].sum() - gross)
            cogs = -float(df["cogs"].sum())
            mkt = -float(df["marketing_spend"].sum()) if "marketing_spend" in cols else 0.0
            fix = -float(df["fixed_cost"].sum()) if "fixed_cost" in cols else 0.0
            final_p = round(gross + subsidy + cogs + mkt + fix, 2)
            artifacts.append(
                build_waterfall_attribution_chart(
                    gross,
                    {"折扣/退货扣减": round(subsidy, 2), "销货成本": round(cogs, 2), "营销费用": round(mkt, 2), "固定成本": round(fix, 2)},
                    final_p,
                    title="全盘营收至净利经营瀑布图",
                )
            )
    return artifacts


def save_chart_html(artifact: ChartArtifact, output_path: str | Path) -> Path:
    """Save a ChartArtifact to a standalone HTML file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    html = (
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
        f"<title>{artifact.title}</title></head><body style='margin:24px;background:#F8FAFC;'>"
        f"{artifact.to_html_fragment(include_plotlyjs='cdn')}</body></html>"
    )
    path.write_text(html, encoding="utf-8")
    return path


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
