"""Proactive Business Anomaly Inspection Radar (3-Sigma + Isolation Forest, v1.5.0).

Scans full tabular business KPI datasets using a dual-engine architecture:
1. Univariate 3-Sigma Z-Score Scanner (catches extreme single-KPI spikes/drops).
2. Multivariate Isolation Forest Scanner (catches cross-KPI structural anomalies
   such as high gross GMV paired with collapsed net margin or bloated COGS).

Enforces Zero-PII scanning before inspection and produces prioritized executive
alerts (`CRITICAL` / `HIGH` / `MEDIUM`) plus a 0-100 operational health score.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    build_provenance_record,
    scan_dataframe_for_pii,
)


@dataclass(frozen=True)
class AnomalyAlert:
    """Single prioritized anomaly alert surfaced by the inspection radar."""

    row_index: int
    entity_label: str
    severity: str
    detectors: tuple[str, ...]
    max_abs_zscore: float
    isolation_score: float
    triggered_columns: tuple[str, ...]
    business_explanation: str


@dataclass(frozen=True)
class AnomalyRadarReport:
    """Full-table proactive anomaly radar inspection report."""

    dataset_id: str
    total_rows: int
    scanned_numeric_cols: tuple[str, ...]
    z_threshold: float
    contamination: float
    sigma_flagged_count: int
    iforest_flagged_count: int
    both_flagged_count: int
    total_unique_anomalies: int
    health_score: float
    alerts: tuple[AnomalyAlert, ...]
    column_stats_df: pd.DataFrame
    summary_markdown: str


def run_anomaly_radar(
    df: pd.DataFrame,
    *,
    dataset_id: str = "anomaly_radar_input",
    entity_col: str | None = None,
    feature_cols: list[str] | None = None,
    z_threshold: float = 3.0,
    contamination: float = 0.05,
    random_state: int = 42,
    top_n_alerts: int = 20,
) -> AnomalyRadarReport:
    """Run dual-engine 3-Sigma + Isolation Forest proactive anomaly inspection."""
    scan_dataframe_for_pii(df, dataset_id=dataset_id)
    if len(df) < 10:
        raise ValueError("Anomaly radar requires at least 10 rows for reliable statistical baselines.")
    if z_threshold <= 0.0:
        raise ValueError("z_threshold must be positive.")
    if not 0.0 < contamination <= 0.5:
        raise ValueError("contamination must be in (0.0, 0.5].")

    if entity_col is None:
        for cand in ("store_id", "channel", "order_id", "sku", "ticker", "region"):
            if cand in df.columns:
                entity_col = cand
                break

    if feature_cols is None:
        raw_num_cols = [
            c
            for c in df.select_dtypes(include=[np.number]).columns
            if not str(c).lower().startswith("is_") and str(c).lower() not in ("id", "index")
        ]
    else:
        raw_num_cols = list(feature_cols)

    # Keep columns with non-zero variance
    valid_cols: list[str] = []
    col_stats_rows: list[dict[str, Any]] = []
    z_matrix: dict[str, np.ndarray] = {}

    for col in raw_num_cols:
        series = pd.to_numeric(df[col], errors="coerce")
        filled = series.fillna(series.median()).to_numpy(dtype=float)
        mean_v = float(np.mean(filled))
        std_v = float(np.std(filled, ddof=1))
        if std_v <= 1e-12:
            continue
        valid_cols.append(col)
        z_vals = (filled - mean_v) / std_v
        z_matrix[col] = z_vals
        flags = np.abs(z_vals) >= z_threshold
        col_stats_rows.append(
            {
                "column": col,
                "mean": round(mean_v, 2),
                "std": round(std_v, 2),
                "min": round(float(np.min(filled)), 2),
                "max": round(float(np.max(filled)), 2),
                "sigma_flagged_rows": int(np.sum(flags)),
                "max_abs_zscore": round(float(np.max(np.abs(z_vals))), 2),
            }
        )

    if not valid_cols:
        raise ValueError("No numeric columns with non-zero variance available for anomaly radar.")

    # Engine 1: 3-Sigma univariate flags per row
    sigma_flags_by_row: dict[int, list[tuple[str, float]]] = {}
    for col in valid_cols:
        z_arr = z_matrix[col]
        for idx, z in enumerate(z_arr):
            if abs(float(z)) >= z_threshold:
                sigma_flags_by_row.setdefault(idx, []).append((col, float(z)))

    # Engine 2: Multivariate Isolation Forest
    feat_df = df[valid_cols].apply(pd.to_numeric, errors="coerce")
    feat_df = feat_df.fillna(feat_df.median())
    scaled = StandardScaler().fit_transform(feat_df.to_numpy(dtype=float))
    iforest = IsolationForest(
        n_estimators=150,
        contamination=contamination,
        random_state=random_state,
    )
    if_preds = iforest.fit_predict(scaled)  # -1 = anomaly, 1 = normal
    if_scores = iforest.decision_function(scaled)  # lower = more anomalous

    sigma_set = set(sigma_flags_by_row.keys())
    iforest_set = {int(i) for i, pred in enumerate(if_preds) if int(pred) == -1}
    both_set = sigma_set & iforest_set
    union_indices = sorted(sigma_set | iforest_set)

    alerts: list[AnomalyAlert] = []
    for idx in union_indices:
        in_sigma = idx in sigma_set
        in_if = idx in iforest_set
        detectors: list[str] = []
        if in_sigma:
            detectors.append("3-Sigma")
        if in_if:
            detectors.append("IsolationForest")

        col_z_pairs = sorted(sigma_flags_by_row.get(idx, []), key=lambda kv: abs(kv[1]), reverse=True)
        row_z_all = [(c, float(z_matrix[c][idx])) for c in valid_cols]
        max_z = max(abs(z) for _, z in row_z_all)
        iso_score = round(float(if_scores[idx]), 4)

        if in_sigma and in_if:
            severity = "CRITICAL"
        elif max_z >= z_threshold + 1.0 or iso_score <= -0.10:
            severity = "HIGH"
        else:
            severity = "MEDIUM"

        if col_z_pairs:
            triggered_cols = tuple(c for c, _ in col_z_pairs[:4])
            desc_parts = [
                f"{c}({'激增' if z > 0 else '骤降'} {z:+.2f}σ)" for c, z in col_z_pairs[:3]
            ]
            explanation = "单指标 3-Sigma 极值偏离：" + "、".join(desc_parts)
            if in_if:
                explanation += f"；且孤立森林多维异常得分={iso_score:.4f}（双重确认）"
        else:
            top_dev = sorted(row_z_all, key=lambda kv: abs(kv[1]), reverse=True)[:3]
            triggered_cols = tuple(c for c, _ in top_dev)
            dev_str = "、".join(f"{c}({z:+.2f}σ)" for c, z in top_dev)
            explanation = (
                f"孤立森林捕获跨指标结构性异常（得分={iso_score:.4f}），"
                f"组合偏离最显著列：{dev_str}"
            )

        ent_label = str(df.iloc[idx][entity_col]) if entity_col else f"row_{idx}"
        alerts.append(
            AnomalyAlert(
                row_index=idx,
                entity_label=ent_label,
                severity=severity,
                detectors=tuple(detectors),
                max_abs_zscore=round(max_z, 2),
                isolation_score=iso_score,
                triggered_columns=triggered_cols,
                business_explanation=explanation,
            )
        )

    sev_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2}
    alerts.sort(key=lambda a: (sev_rank[a.severity], -a.max_abs_zscore, a.isolation_score))
    top_alerts = tuple(alerts[:top_n_alerts])

    anomaly_ratio = len(union_indices) / max(len(df), 1)
    crit_penalty = len(both_set) / max(len(df), 1) * 40.0
    health_score = round(max(0.0, min(100.0, 100.0 - anomaly_ratio * 100.0 - crit_penalty)), 2)

    lines = [
        f"### 经营异常主动巡检雷达报告（`{dataset_id}`）",
        f"- **扫描规模**：`{len(df)}` 行 × `{len(valid_cols)}` 个数值 KPI 列 | 健康度评分：**`{health_score}/100`**",
        f"- **双引擎命中统计**：3-Sigma 命中 `{len(sigma_set)}` 条 | 孤立森林命中 `{len(iforest_set)}` 条 | **双重确认 (CRITICAL)** `{len(both_set)}` 条 | 去重总异常 `{len(union_indices)}` 条",
    ]
    for al in top_alerts[:6]:
        lines.append(
            f"  - [{al.severity}] `{al.entity_label}` ({'+'.join(al.detectors)}): {al.business_explanation}"
        )

    return AnomalyRadarReport(
        dataset_id=dataset_id,
        total_rows=len(df),
        scanned_numeric_cols=tuple(valid_cols),
        z_threshold=z_threshold,
        contamination=contamination,
        sigma_flagged_count=len(sigma_set),
        iforest_flagged_count=len(iforest_set),
        both_flagged_count=len(both_set),
        total_unique_anomalies=len(union_indices),
        health_score=health_score,
        alerts=top_alerts,
        column_stats_df=pd.DataFrame(col_stats_rows),
        summary_markdown="\n".join(lines),
    )


def generate_store_anomaly_radar_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord, dict[str, Any]]:
    """Generate Zero-PII 180-store operational KPI dataset with 6 injected anomalies (SYNTH_STORE_RADAR_V15)."""
    rng = np.random.default_rng(seed)
    n_stores = 180
    regions = ["East", "South", "North", "West"]
    tiers = ["Tier1", "Tier2", "Tier3"]

    rows: list[dict[str, Any]] = []
    for i in range(n_stores):
        store_id = f"ST_{i + 1:03d}"
        region = regions[i % len(regions)]
        tier = tiers[i % len(tiers)]
        cups = float(rng.normal(460.0, 38.0))
        asp = float(rng.normal(13.2, 0.7))
        gross = cups * 30.0 * (asp * 1.25)
        net_rev = cups * 30.0 * asp
        cogs = net_rev * float(rng.normal(0.36, 0.015))
        mkt = net_rev * float(rng.normal(0.08, 0.01))
        fixed = float(rng.normal(52000.0, 2800.0))
        op_profit = net_rev - cogs - mkt - fixed
        rows.append(
            {
                "store_id": store_id,
                "region": region,
                "city_tier": tier,
                "daily_cups": round(cups, 2),
                "net_asp": round(asp, 2),
                "gross_gmv": round(gross, 2),
                "net_revenue": round(net_rev, 2),
                "cogs": round(cogs, 2),
                "marketing_spend": round(mkt, 2),
                "store_op_profit": round(op_profit, 2),
            }
        )

    df = pd.DataFrame(rows)

    # Inject 3 univariate extreme 3-Sigma anomalies (indices 10, 45, 90)
    df.loc[10, "daily_cups"] = 145.0
    df.loc[10, "net_revenue"] = 58000.0
    df.loc[10, "store_op_profit"] = -28000.0

    df.loc[45, "marketing_spend"] = 58000.0
    df.loc[45, "store_op_profit"] = -14000.0

    df.loc[90, "net_asp"] = 7.4
    df.loc[90, "net_revenue"] = 102000.0
    df.loc[90, "store_op_profit"] = -9500.0

    # Inject 3 multivariate structural anomalies (indices 120, 150, 175):
    # High gross_gmv / normal cups but severely distorted COGS + margin erosion
    for idx in (120, 150, 175):
        df.loc[idx, "gross_gmv"] = 285000.0
        df.loc[idx, "net_revenue"] = 142000.0
        df.loc[idx, "cogs"] = 112000.0
        df.loc[idx, "marketing_spend"] = 24000.0
        df.loc[idx, "store_op_profit"] = -46000.0

    ground_truth = {
        "univariate_store_ids": ["ST_011", "ST_046", "ST_091"],
        "multivariate_store_ids": ["ST_121", "ST_151", "ST_176"],
        "all_injected_store_ids": ["ST_011", "ST_046", "ST_091", "ST_121", "ST_151", "ST_176"],
    }
    prov = build_provenance_record(
        df,
        dataset_id="SYNTH_STORE_RADAR_V15",
        industry_domain="连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达)",
        source_category="Class-S (Programmatic Synthetic Data)",
        source_description="180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达",
        time_span="2026-12 月度门店快照",
        acquisition_method=f"generate_store_anomaly_radar_benchmark(seed={seed}) 程序化合成，无真实隐私字段",
    )
    return df, prov, ground_truth


__all__ = [
    "AnomalyAlert",
    "AnomalyRadarReport",
    "generate_store_anomaly_radar_benchmark",
    "run_anomaly_radar",
]
