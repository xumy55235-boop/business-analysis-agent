"""v0.5.0 Time-Series Forecasting, LightGBM Modeling & TreeSHAP Test Suite (TC-ML-026 .. TC-ML-029)."""

from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.analytics.forecasting_ml import (
    forecast_seasonal_time_series,
    generate_forecasting_and_churn_benchmarks,
    train_churn_prediction_with_shap,
    train_lightgbm_demand_with_shap,
)


def test_tc_ml_026_seasonal_sarimax_and_holt_winters() -> None:
    """TC-ML-026: Verify 14-day SARIMAX & Holt-Winters forecasts, low backtest MAPE & CI ordering."""
    datasets, provs = generate_forecasting_and_churn_benchmarks(seed=42)
    assert all(p.pii_scan_passed for p in provs)
    df_demand = datasets["SYNTH_DAILY_DEMAND_V5"]
    assert len(df_demand) == 180

    for method in ("sarimax", "holt_winters"):
        rep = forecast_seasonal_time_series(
            df_demand,
            date_col="order_date",
            target_col="daily_cups",
            horizon=14,
            seasonal_period=7,
            method=method,
        )
        assert rep.horizon == 14
        assert len(rep.forecast_table) == 14
        assert rep.backtest_mape_pct < 15.0
        assert rep.forecast_total > 0.0
        # Strict confidence band ordering for every future day
        t = rep.forecast_table
        assert bool((t["ci_95_low"] <= t["ci_80_low"]).all())
        assert bool((t["ci_80_low"] <= t["point_forecast"]).all())
        assert bool((t["point_forecast"] <= t["ci_80_high"]).all())
        assert bool((t["ci_80_high"] <= t["ci_95_high"]).all())


def test_tc_ml_027_lightgbm_demand_and_shap_drivers() -> None:
    """TC-ML-027: Verify LightGBM multi-factor demand accuracy and TreeSHAP driver signs."""
    datasets, _ = generate_forecasting_and_churn_benchmarks(seed=42)
    df_demand = datasets["SYNTH_DAILY_DEMAND_V5"]
    feat_cols = [
        "day_of_week",
        "is_weekend",
        "is_holiday",
        "temperature_c",
        "rain_mm",
        "promo_discount_pct",
        "lag_7d_cups",
    ]
    rep = train_lightgbm_demand_with_shap(df_demand, feature_cols=feat_cols, seed=42)
    assert rep.test_r2 > 0.65
    assert rep.test_mape_pct < 8.0
    assert rep.top_positive_driver in {"promo_discount_pct", "is_weekend", "temperature_c", "lag_7d_cups"}
    assert rep.top_negative_driver == "rain_mm"
    assert abs(float(rep.shap_driver_table["importance_share_pct"].sum()) - 100.0) <= 0.1


def test_tc_ml_028_churn_classifier_auc_and_shap() -> None:
    """TC-ML-028: Verify LightGBM churn classifier ROC-AUC > 0.80 and SHAP top risk driver."""
    datasets, _ = generate_forecasting_and_churn_benchmarks(seed=42)
    df_churn = datasets["SYNTH_CHURN_FEATURES_V5"]
    feat_cols = [
        "recency_days",
        "orders_90d",
        "avg_discount_rate",
        "complaint_tickets",
        "tenure_months",
    ]
    rep = train_churn_prediction_with_shap(df_churn, feature_cols=feat_cols, seed=42)
    assert rep.test_roc_auc > 0.80
    assert rep.precision_at_top_20_pct > rep.base_churn_rate_pct
    assert rep.high_risk_customer_count > 0
    assert rep.top_churn_risk_driver in {"recency_days", "complaint_tickets", "avg_discount_rate"}


def test_tc_ml_029_code_act_forecasting_end_to_end() -> None:
    """TC-ML-029: End-to-end 5-stage Code-Act pipeline running SARIMAX + LightGBM + SHAP & Churn."""
    datasets, provs = generate_forecasting_and_churn_benchmarks(seed=42)
    agent = CodeActBusinessAgent()

    # 1. Demand Forecasting + SHAP
    res_fc = agent.analyze(
        question="预测未来14天门店日度杯量(含置信区间)，并用LightGBM和SHAP量化促销与天气的驱动贡献",
        tables=[
            TableInputSpec(
                table_name="daily_demand",
                source=datasets["SYNTH_DAILY_DEMAND_V5"],
                industry_domain=provs[0].industry_domain,
                source_category=provs[0].source_category,
                source_description=provs[0].source_description,
                time_span=provs[0].time_span,
                acquisition_method=provs[0].acquisition_method,
                primary_key="order_date",
                non_negative_cols=("daily_cups", "rain_mm", "promo_discount_pct"),
                date_cols=("order_date",),
            )
        ],
    )
    assert res_fc.plan.industry_domain == "forecasting_ml_shap"
    assert res_fc.audit_report.verdict == "AUDIT_PASSED"
    assert res_fc.computed_metrics["lgb_test_r2"] > 0.65
    assert "TreeSHAP Feature Driver Attribution" in res_fc.executive_report_markdown

    # 2. Churn Risk Modeling + SHAP
    res_ch = agent.analyze(
        question="构建会员30天流失预警LightGBM模型，并用SHAP解释核心流失风险因子",
        tables=[
            TableInputSpec(
                table_name="churn_features",
                source=datasets["SYNTH_CHURN_FEATURES_V5"],
                industry_domain=provs[1].industry_domain,
                source_category=provs[1].source_category,
                source_description=provs[1].source_description,
                time_span=provs[1].time_span,
                acquisition_method=provs[1].acquisition_method,
                primary_key="member_id_sha256",
                non_negative_cols=("recency_days", "orders_90d", "complaint_tickets"),
            )
        ],
    )
    assert res_ch.plan.industry_domain == "forecasting_ml_shap"
    assert res_ch.audit_report.verdict == "AUDIT_PASSED"
    assert res_ch.computed_metrics["test_roc_auc"] > 0.80
