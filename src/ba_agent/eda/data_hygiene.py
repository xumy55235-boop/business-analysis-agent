"""Automated EDA profiler, multi-format loader, and deterministic dirty-data cleaning engine."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    anonymize_identifier,
    build_provenance_record,
)


@dataclass(frozen=True)
class DataHygieneReport:
    """Auditable data quality profiling and cleaning reconciliation report."""

    dataset_id: str
    raw_rows: int
    raw_columns: int
    clean_rows: int
    duplicate_pk_removed: int
    null_critical_removed: int
    negative_anomalies_removed: int
    iqr_outliers_flagged: int
    retention_rate_pct: float
    null_rate_by_column: dict[str, float]
    numeric_summary: dict[str, dict[str, float]]
    accounting_closed: bool


def load_compliant_business_table(
    source: pd.DataFrame | str | Path,
    *,
    dataset_id: str,
    industry_domain: str,
    source_category: str,
    source_description: str,
    time_span: str,
    acquisition_method: str,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Load CSV/Parquet/Excel/JSON or DataFrame and enforce mandatory Zero-PII & provenance gate."""
    if isinstance(source, pd.DataFrame):
        df = source.copy()
    else:
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")
        suffix = path.suffix.lower()
        if suffix == ".csv":
            df = pd.read_csv(path)
        elif suffix == ".parquet":
            df = pd.read_parquet(path)
        elif suffix in {".xlsx", ".xls"}:
            df = pd.read_excel(path)
        elif suffix == ".json":
            df = pd.read_json(path)
        else:
            raise ValueError(f"Unsupported table file format: '{suffix}'")

    provenance = build_provenance_record(
        df,
        dataset_id=dataset_id,
        industry_domain=industry_domain,
        source_category=source_category,
        source_description=source_description,
        time_span=time_span,
        acquisition_method=acquisition_method,
    )
    return df, provenance


def profile_and_clean_dataset(
    df: pd.DataFrame,
    *,
    dataset_id: str,
    primary_key: str | None = None,
    critical_not_null_cols: tuple[str, ...] = (),
    non_negative_cols: tuple[str, ...] = (),
    date_cols: tuple[str, ...] = (),
    iqr_outlier_cols: tuple[str, ...] = (),
) -> tuple[pd.DataFrame, DataHygieneReport]:
    """Profile raw dataset quality, remove structural defects, flag IQR outliers, and verify closure."""
    raw_rows = len(df)
    raw_columns = len(df.columns)
    if raw_rows == 0:
        raise ValueError(f"Dataset '{dataset_id}' is empty (0 rows).")

    null_rates = {
        str(col): round(float(df[col].isna().mean() * 100.0), 2) for col in df.columns
    }

    work = df.copy()

    # Step 1: Normalize date columns so unparseable strings become NaT
    for dcol in date_cols:
        if dcol in work.columns:
            work[dcol] = pd.to_datetime(work[dcol], errors="coerce")

    # Step 2: Remove duplicate primary keys (keep first occurrence)
    dup_removed = 0
    if primary_key and primary_key in work.columns:
        before = len(work)
        work = work.drop_duplicates(subset=[primary_key], keep="first").copy()
        dup_removed = before - len(work)

    # Step 3: Remove rows missing critical required columns (including unparseable dates)
    crit_cols = [c for c in (*critical_not_null_cols, *date_cols) if c in work.columns]
    # Deduplicate column names while preserving order
    crit_cols_unique = list(dict.fromkeys(crit_cols))
    null_crit_removed = 0
    if crit_cols_unique:
        before = len(work)
        work = work.dropna(subset=crit_cols_unique).copy()
        null_crit_removed = before - len(work)

    # Step 4: Remove invalid negative business anomalies (e.g. negative quantity or negative price)
    neg_removed = 0
    valid_non_neg = [c for c in non_negative_cols if c in work.columns]
    if valid_non_neg:
        before = len(work)
        neg_mask = pd.Series(False, index=work.index)
        for ncol in valid_non_neg:
            numeric_series = pd.to_numeric(work[ncol], errors="coerce")
            neg_mask = neg_mask | (numeric_series < 0) | numeric_series.isna()
        work = work.loc[~neg_mask].copy()
        neg_removed = before - len(work)

    # Step 5: Flag statistical extreme outliers via 1.5 * IQR rule (flagged, not blindly dropped)
    outlier_flag = pd.Series(False, index=work.index)
    for ocol in iqr_outlier_cols:
        if ocol in work.columns and len(work) >= 4:
            s = pd.to_numeric(work[ocol], errors="coerce").dropna()
            if not s.empty:
                q1 = float(s.quantile(0.25))
                q3 = float(s.quantile(0.75))
                iqr = q3 - q1
                upper_fence = q3 + 1.5 * iqr
                lower_fence = q1 - 1.5 * iqr
                col_vals = pd.to_numeric(work[ocol], errors="coerce")
                outlier_flag = outlier_flag | (col_vals > upper_fence) | (col_vals < lower_fence)

    work["is_iqr_outlier"] = outlier_flag
    outliers_count = int(outlier_flag.sum())

    clean_rows = len(work)
    accounting_closed = (
        raw_rows - dup_removed - null_crit_removed - neg_removed
    ) == clean_rows
    retention_pct = round((clean_rows / raw_rows) * 100.0, 2)

    numeric_summary: dict[str, dict[str, float]] = {}
    for col in work.select_dtypes(include=[np.number]).columns:
        s = work[col].dropna()
        if not s.empty:
            numeric_summary[str(col)] = {
                "sum": round(float(s.sum()), 2),
                "mean": round(float(s.mean()), 2),
                "median": round(float(s.median()), 2),
                "min": round(float(s.min()), 2),
                "max": round(float(s.max()), 2),
            }

    report = DataHygieneReport(
        dataset_id=dataset_id,
        raw_rows=raw_rows,
        raw_columns=raw_columns,
        clean_rows=clean_rows,
        duplicate_pk_removed=dup_removed,
        null_critical_removed=null_crit_removed,
        negative_anomalies_removed=neg_removed,
        iqr_outliers_flagged=outliers_count,
        retention_rate_pct=retention_pct,
        null_rate_by_column=null_rates,
        numeric_summary=numeric_summary,
        accounting_closed=accounting_closed,
    )
    return work.reset_index(drop=True), report


def generate_dirty_omniretail_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord, dict[str, int]]:
    """Generate a 1,200-row Class-S synthetic dirty transaction ledger with exact Ground Truth.

    Injected defects over 1,135 valid base orders + 35 duplicates + 18 negative anomalies + 12 missing dates:
        Total raw rows = 1,200
        Duplicate order_id rows = 35
        Missing order_date rows = 12
        Negative quantity/amount rows = 18
        Expected clean rows = 1,135 (including 10 high-value corporate bulk orders flagged as IQR outliers)
    """
    rng = np.random.default_rng(seed)
    n_valid = 1135

    base_dates = pd.date_range("2026-07-01", "2026-09-30", freq="D")
    chosen_dates = rng.choice(base_dates, size=n_valid)
    date_strs = [pd.Timestamp(d).strftime("%Y-%m-%d") for d in chosen_dates]

    quantities = rng.integers(1, 6, size=n_valid).astype(int)
    list_prices = rng.choice([14.0, 16.0, 18.0, 22.0, 26.0], size=n_valid)
    discount_rates = rng.choice([0.0, 0.15, 0.30, 0.45], p=[0.25, 0.30, 0.30, 0.15], size=n_valid)
    net_amounts = (quantities * list_prices * (1.0 - discount_rates)).round(2)

    # Inject 10 legitimate high-value enterprise group orders (extreme IQR outliers, not errors)
    quantities[:10] = 150
    net_amounts[:10] = (150 * 18.0 * 0.85)

    member_hashes = [
        anonymize_identifier(f"SYNTH_MEMBER_{idx % 320:04d}") for idx in range(n_valid)
    ]

    valid_df = pd.DataFrame(
        {
            "order_id": [f"ORD-2026Q3-{i:05d}" for i in range(1, n_valid + 1)],
            "store_id": rng.choice([f"STR-{i:03d}" for i in range(1, 25)], size=n_valid),
            "region": rng.choice(["East", "North", "South", "West"], p=[0.4, 0.25, 0.2, 0.15], size=n_valid),
            "channel": rng.choice(["MiniApp_Pickup", "Delivery", "DineIn"], p=[0.55, 0.30, 0.15], size=n_valid),
            "member_id_sha256": member_hashes,
            "order_date": date_strs,
            "quantity": quantities,
            "gross_amount": (quantities * list_prices).round(2),
            "net_amount": net_amounts,
        }
    )

    # Defect 1: 35 exact duplicate primary-key rows
    dup_df = valid_df.iloc[20:55].copy()

    # Defect 2: 12 rows with missing/corrupted order_date (unique order_ids)
    null_date_df = pd.DataFrame(
        {
            "order_id": [f"ORD-NULLDATE-{i:03d}" for i in range(1, 13)],
            "store_id": "STR-001",
            "region": "East",
            "channel": "MiniApp_Pickup",
            "member_id_sha256": [anonymize_identifier(f"SYNTH_ND_{i}") for i in range(12)],
            "order_date": [None] * 8 + ["INVALID_DATE"] * 4,
            "quantity": 2,
            "gross_amount": 36.0,
            "net_amount": 25.2,
        }
    )

    # Defect 3: 18 rows with invalid negative quantity or negative net_amount (POS test voids)
    neg_df = pd.DataFrame(
        {
            "order_id": [f"ORD-NEGVOID-{i:03d}" for i in range(1, 19)],
            "store_id": "STR-002",
            "region": "North",
            "channel": "Delivery",
            "member_id_sha256": [anonymize_identifier(f"SYNTH_NEG_{i}") for i in range(18)],
            "order_date": "2026-08-15",
            "quantity": [-1] * 9 + [2] * 9,
            "gross_amount": 32.0,
            "net_amount": [19.8] * 9 + [-19.8] * 9,
        }
    )

    raw_dirty_df = pd.concat([valid_df, dup_df, null_date_df, neg_df], ignore_index=True)
    # Shuffle deterministically
    shuffled_idx = rng.permutation(len(raw_dirty_df))
    raw_dirty_df = raw_dirty_df.iloc[shuffled_idx].reset_index(drop=True)

    provenance = build_provenance_record(
        raw_dirty_df,
        dataset_id="SYNTH_DIRTY_ORDERS_V2",
        industry_domain="全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)",
        source_description="含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集",
        time_span="2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders)",
        acquisition_method="ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)",
    )

    ground_truth = {
        "raw_rows": 1200,
        "duplicate_pk_removed": 35,
        "null_critical_removed": 12,
        "negative_anomalies_removed": 18,
        "expected_clean_rows": 1135,
        "injected_group_outliers": 10,
    }
    return raw_dirty_df, provenance, ground_truth
