"""Time-Series Forecasting (SARIMAX / Holt-Winters), LightGBM Modeling & TreeSHAP Attribution (v0.5.0)."""

import math
import warnings
from dataclasses import dataclass

import lightgbm as lgb
import numpy as np
import pandas as pd
import shap
from scipy import stats
from sklearn.metrics import mean_absolute_error, r2_score, roc_auc_score
from sklearn.model_selection import train_test_split
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

from ba_agent.compliance.privacy_guard import (
    DataProvenanceRecord,
    anonymize_identifier,
    build_provenance_record,
)


@dataclass(frozen=True)
class TimeSeriesForecastReport:
    """Seasonal time-series backtest accuracy and multi-horizon prediction intervals."""

    model_name: str
    history_periods: int
    horizon: int
    seasonal_period: int
    backtest_mape_pct: float
    backtest_rmse: float
    forecast_total: float
    forecast_mean: float
    forecast_table: pd.DataFrame


@dataclass(frozen=True)
class LightGBMDemandSHAPReport:
    """Multi-factor LightGBM demand regression metrics and ranked TreeSHAP driver attribution."""

    train_rows: int
    test_rows: int
    test_mae: float
    test_mape_pct: float
    test_r2: float
    top_positive_driver: str
    top_negative_driver: str
    shap_driver_table: pd.DataFrame


@dataclass(frozen=True)
class ChurnPredictionSHAPReport:
    """LightGBM customer churn probability classifier metrics and TreeSHAP risk drivers."""

    train_rows: int
    test_rows: int
    base_churn_rate_pct: float
    test_roc_auc: float
    precision_at_top_20_pct: float
    high_risk_customer_count: int
    top_churn_risk_driver: str
    shap_driver_table: pd.DataFrame


def forecast_seasonal_time_series(
    df: pd.DataFrame,
    *,
    date_col: str = "order_date",
    target_col: str = "daily_cups",
    horizon: int = 14,
    seasonal_period: int = 7,
    method: str = "sarimax",
) -> TimeSeriesForecastReport:
    """Backtest and forecast a seasonal business time series with 80% & 95% confidence bands."""
    if date_col not in df.columns or target_col not in df.columns:
        raise ValueError(f"Required columns '{date_col}' and '{target_col}' missing.")

    work = df[[date_col, target_col]].dropna().copy()
    work[date_col] = pd.to_datetime(work[date_col])
    work = work.sort_values(date_col).reset_index(drop=True)
    y = work[target_col].astype(float).to_numpy()
    if len(y) < max(24, seasonal_period * 3):
        raise ValueError("Time series requires at least 3 full seasonal cycles for reliable fitting.")

    bt_len = min(horizon, max(7, len(y) // 6))
    y_train, y_val = y[:-bt_len], y[-bt_len:]
    method_norm = method.strip().lower()

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if method_norm == "holt_winters":
            model_label = f"Holt-Winters Additive (s={seasonal_period})"
            bt_fit = ExponentialSmoothing(
                y_train,
                trend="add",
                seasonal="add",
                seasonal_periods=seasonal_period,
            ).fit(optimized=True)
            bt_pred = np.asarray(bt_fit.forecast(bt_len), dtype=float)

            full_fit = ExponentialSmoothing(
                y,
                trend="add",
                seasonal="add",
                seasonal_periods=seasonal_period,
            ).fit(optimized=True)
            pt_fc = np.asarray(full_fit.forecast(horizon), dtype=float)
            resid_std = float(np.std(full_fit.resid, ddof=1))
            steps = np.sqrt(np.arange(1, horizon + 1, dtype=float))
            z80 = float(stats.norm.ppf(0.90))
            z95 = float(stats.norm.ppf(0.975))
            ci80_low = pt_fc - z80 * resid_std * steps
            ci80_high = pt_fc + z80 * resid_std * steps
            ci95_low = pt_fc - z95 * resid_std * steps
            ci95_high = pt_fc + z95 * resid_std * steps
        else:
            model_label = f"SARIMAX(1,1,1)x(1,0,1,{seasonal_period})"
            bt_fit = SARIMAX(
                y_train,
                order=(1, 1, 1),
                seasonal_order=(1, 0, 1, seasonal_period),
                enforce_stationarity=False,
                enforce_invertibility=False,
            ).fit(disp=False)
            bt_pred = np.asarray(bt_fit.forecast(steps=bt_len), dtype=float)

            full_fit = SARIMAX(
                y,
                order=(1, 1, 1),
                seasonal_order=(1, 0, 1, seasonal_period),
                enforce_stationarity=False,
                enforce_invertibility=False,
            ).fit(disp=False)
            fc_obj = full_fit.get_forecast(steps=horizon)
            pt_fc = np.asarray(fc_obj.predicted_mean, dtype=float)
            ci80 = np.asarray(fc_obj.conf_int(alpha=0.20), dtype=float)
            ci95 = np.asarray(fc_obj.conf_int(alpha=0.05), dtype=float)
            ci80_low, ci80_high = ci80[:, 0], ci80[:, 1]
            ci95_low, ci95_high = ci95[:, 0], ci95[:, 1]

    safe_denom = np.where(np.abs(y_val) > 1e-6, np.abs(y_val), 1.0)
    bt_mape = float(np.mean(np.abs((y_val - bt_pred) / safe_denom)) * 100.0)
    bt_rmse = float(np.sqrt(np.mean((y_val - bt_pred) ** 2)))

    last_date = pd.Timestamp(work[date_col].iloc[-1])
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=horizon, freq="D")

    fc_table = pd.DataFrame(
        {
            "forecast_date": [d.strftime("%Y-%m-%d") for d in future_dates],
            "point_forecast": np.round(pt_fc, 2),
            "ci_80_low": np.round(ci80_low, 2),
            "ci_80_high": np.round(ci80_high, 2),
            "ci_95_low": np.round(ci95_low, 2),
            "ci_95_high": np.round(ci95_high, 2),
        }
    )

    return TimeSeriesForecastReport(
        model_name=model_label,
        history_periods=len(y),
        horizon=horizon,
        seasonal_period=seasonal_period,
        backtest_mape_pct=round(bt_mape, 2),
        backtest_rmse=round(bt_rmse, 2),
        forecast_total=round(float(np.sum(pt_fc)), 2),
        forecast_mean=round(float(np.mean(pt_fc)), 2),
        forecast_table=fc_table,
    )


def _summarize_shap_drivers(
    feature_names: list[str],
    x_eval: pd.DataFrame,
    shap_matrix: np.ndarray,
) -> pd.DataFrame:
    """Summarize TreeSHAP feature importance and directional lift correlation."""
    rows: list[dict[str, object]] = []
    for idx, feat in enumerate(feature_names):
        sv = shap_matrix[:, idx].astype(float)
        fv = x_eval[feat].astype(float).to_numpy()
        mean_abs = float(np.mean(np.abs(sv)))
        if np.std(fv) > 1e-9 and np.std(sv) > 1e-9:
            corr = float(np.corrcoef(fv, sv)[0, 1])
        else:
            corr = 0.0
        direction = "POSITIVE_DRIVER" if corr >= 0 else "NEGATIVE_DRIVER"
        rows.append(
            {
                "feature": feat,
                "mean_abs_shap": round(mean_abs, 4),
                "signed_direction_corr": round(corr, 4),
                "direction": direction,
            }
        )
    out = pd.DataFrame(rows).sort_values("mean_abs_shap", ascending=False).reset_index(drop=True)
    total_abs = float(out["mean_abs_shap"].sum())
    out["importance_share_pct"] = (
        (out["mean_abs_shap"] / total_abs * 100.0).round(2) if total_abs > 0 else 0.0
    )
    return out


def train_lightgbm_demand_with_shap(
    df: pd.DataFrame,
    *,
    feature_cols: list[str],
    target_col: str = "daily_cups",
    test_ratio: float = 0.20,
    seed: int = 42,
) -> LightGBMDemandSHAPReport:
    """Train chronological LightGBM demand model and compute TreeSHAP driver contributions."""
    missing = (set(feature_cols) | {target_col}) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns for LightGBM demand model: {sorted(missing)}")

    work = df[[*feature_cols, target_col]].dropna().reset_index(drop=True)
    split_idx = max(10, int(len(work) * (1.0 - test_ratio)))
    x_train = work[feature_cols].iloc[:split_idx]
    y_train = work[target_col].iloc[:split_idx].astype(float)
    x_test = work[feature_cols].iloc[split_idx:]
    y_test = work[target_col].iloc[split_idx:].astype(float)

    model = lgb.LGBMRegressor(
        n_estimators=80,
        learning_rate=0.08,
        num_leaves=15,
        min_child_samples=8,
        random_state=seed,
        verbose=-1,
    )
    model.fit(x_train, y_train)
    preds = np.asarray(model.predict(x_test), dtype=float)

    mae = float(mean_absolute_error(y_test, preds))
    safe_y = np.where(np.abs(y_test.to_numpy()) > 1e-6, np.abs(y_test.to_numpy()), 1.0)
    mape = float(np.mean(np.abs((y_test.to_numpy() - preds) / safe_y)) * 100.0)
    r2 = float(r2_score(y_test, preds))

    explainer = shap.TreeExplainer(model)
    shap_vals = np.asarray(explainer.shap_values(x_test), dtype=float)
    driver_table = _summarize_shap_drivers(feature_cols, x_test, shap_vals)

    pos_rows = driver_table[driver_table["direction"] == "POSITIVE_DRIVER"]
    neg_rows = driver_table[driver_table["direction"] == "NEGATIVE_DRIVER"]
    top_pos = str(pos_rows.iloc[0]["feature"]) if not pos_rows.empty else str(driver_table.iloc[0]["feature"])
    top_neg = str(neg_rows.iloc[0]["feature"]) if not neg_rows.empty else "NONE"

    return LightGBMDemandSHAPReport(
        train_rows=len(x_train),
        test_rows=len(x_test),
        test_mae=round(mae, 2),
        test_mape_pct=round(mape, 2),
        test_r2=round(r2, 4),
        top_positive_driver=top_pos,
        top_negative_driver=top_neg,
        shap_driver_table=driver_table,
    )


def train_churn_prediction_with_shap(
    df: pd.DataFrame,
    *,
    feature_cols: list[str],
    target_col: str = "churned_30d",
    high_risk_threshold: float = 0.65,
    seed: int = 42,
) -> ChurnPredictionSHAPReport:
    """Train LightGBM binary churn classifier and rank risk drivers via TreeSHAP."""
    missing = (set(feature_cols) | {target_col}) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns for churn model: {sorted(missing)}")

    work = df[[*feature_cols, target_col]].dropna().reset_index(drop=True)
    x_all = work[feature_cols]
    y_all = work[target_col].astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        x_all,
        y_all,
        test_size=0.25,
        random_state=seed,
        stratify=y_all,
    )

    clf = lgb.LGBMClassifier(
        n_estimators=80,
        learning_rate=0.08,
        num_leaves=15,
        min_child_samples=10,
        random_state=seed,
        verbose=-1,
    )
    clf.fit(x_train, y_train)
    probs = np.asarray(clf.predict_proba(x_test)[:, 1], dtype=float)
    auc = float(roc_auc_score(y_test, probs))

    # Precision among Top 20% highest-risk scored customers
    top_k = max(1, round(len(probs) * 0.20))
    top_idx = np.argsort(probs)[::-1][:top_k]
    precision_top20 = float(np.mean(y_test.to_numpy()[top_idx]) * 100.0)
    high_risk_cnt = int(np.sum(probs >= high_risk_threshold))

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        explainer = shap.TreeExplainer(clf)
        raw_shap = explainer.shap_values(x_test)
    if isinstance(raw_shap, list):
        shap_pos = np.asarray(raw_shap[1], dtype=float)
    elif np.ndim(raw_shap) == 3:
        shap_pos = np.asarray(raw_shap[:, :, 1], dtype=float)
    else:
        shap_pos = np.asarray(raw_shap, dtype=float)

    driver_table = _summarize_shap_drivers(feature_cols, x_test, shap_pos)
    pos_drivers = driver_table[driver_table["direction"] == "POSITIVE_DRIVER"]
    top_risk = (
        str(pos_drivers.iloc[0]["feature"])
        if not pos_drivers.empty
        else str(driver_table.iloc[0]["feature"])
    )

    return ChurnPredictionSHAPReport(
        train_rows=len(x_train),
        test_rows=len(x_test),
        base_churn_rate_pct=round(float(y_all.mean() * 100.0), 2),
        test_roc_auc=round(auc, 4),
        precision_at_top_20_pct=round(precision_top20, 2),
        high_risk_customer_count=high_risk_cnt,
        top_churn_risk_driver=top_risk,
        shap_driver_table=driver_table,
    )


def generate_forecasting_and_churn_benchmarks(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Generate Class-S zero-PII daily demand time-series (180d) & churn dataset (800 users)."""
    rng = np.random.default_rng(seed)

    # 1. Daily Store Demand Time Series (180 days: 2026-04-01 to 2026-09-27)
    dates = pd.date_range("2026-04-01", periods=180, freq="D")
    t = np.arange(180, dtype=float)
    dow = dates.day_of_week.to_numpy()
    is_weekend = (dow >= 5).astype(int)
    is_holiday = np.isin(dates.strftime("%m-%d"), ["05-01", "05-02", "05-03", "06-19", "09-25"]).astype(int)
    temp_c = np.round(22.0 + 7.5 * np.sin((t / 180.0) * math.pi) + rng.normal(0, 2.2, size=180), 1)
    promo_disc = np.round(rng.choice([0.0, 0.10, 0.20, 0.35], p=[0.35, 0.25, 0.25, 0.15], size=180), 2)
    rain_mm = np.round(np.where(rng.random(180) < 0.28, rng.uniform(6.0, 38.0, size=180), 0.0), 1)

    # Structural demand equation: mild trend + weekly seasonality + promo lift + temperature lift - rain drag
    daily_cups = (
        440.0
        + 0.12 * t
        + 68.0 * is_weekend
        + 120.0 * is_holiday
        + 290.0 * promo_disc
        + 4.2 * (temp_c - 22.0)
        - 2.6 * rain_mm
        + rng.normal(0, 11.0, size=180)
    )
    daily_cups = np.round(np.clip(daily_cups, 150.0, None), 1)
    lag_7d = pd.Series(daily_cups).shift(7).bfill().round(1).to_numpy()

    df_demand = pd.DataFrame(
        {
            "order_date": [d.strftime("%Y-%m-%d") for d in dates],
            "day_of_week": dow,
            "is_weekend": is_weekend,
            "is_holiday": is_holiday,
            "temperature_c": temp_c,
            "rain_mm": rain_mm,
            "promo_discount_pct": promo_disc,
            "lag_7d_cups": lag_7d,
            "daily_cups": daily_cups,
        }
    )

    # 2. Customer Churn Behavioral Features (800 salted-SHA256 anonymized members)
    n_users = 800
    recency_days = rng.integers(1, 95, size=n_users)
    orders_90d = rng.integers(1, 28, size=n_users)
    avg_disc = np.round(rng.uniform(0.05, 0.55, size=n_users), 3)
    complaints = rng.choice([0, 1, 2, 3], p=[0.74, 0.16, 0.07, 0.03], size=n_users)
    tenure_m = rng.integers(1, 36, size=n_users)

    logit = (
        -1.9
        + 0.065 * recency_days
        - 0.18 * orders_90d
        + 1.6 * avg_disc
        + 1.25 * complaints
        - 0.03 * tenure_m
        + rng.normal(0, 0.65, size=n_users)
    )
    prob = 1.0 / (1.0 + np.exp(-logit))
    churned = (rng.random(n_users) < prob).astype(int)

    df_churn = pd.DataFrame(
        {
            "member_id_sha256": [anonymize_identifier(f"CHURN_USER_{i:05d}") for i in range(n_users)],
            "recency_days": recency_days,
            "orders_90d": orders_90d,
            "avg_discount_rate": avg_disc,
            "complaint_tickets": complaints,
            "tenure_months": tenure_m,
            "churned_30d": churned,
        }
    )

    prov_demand = build_provenance_record(
        df_demand,
        dataset_id="SYNTH_DAILY_DEMAND_V5",
        industry_domain="零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据）",
        time_span="2026-04-01 to 2026-09-27 (180-Day Daily Series)",
        acquisition_method="ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)",
    )
    prov_churn = build_provenance_record(
        df_churn,
        dataset_id="SYNTH_CHURN_FEATURES_V5",
        industry_domain="全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)",
        source_description="800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据）",
        time_span="2026-Q3 90-Day Behavioral Snapshot",
        acquisition_method="ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)",
    )
    return (
        {"SYNTH_DAILY_DEMAND_V5": df_demand, "SYNTH_CHURN_FEATURES_V5": df_churn},
        [prov_demand, prov_churn],
    )
