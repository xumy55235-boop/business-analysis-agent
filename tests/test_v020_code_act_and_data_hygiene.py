"""v0.2.0 Automated Data Hygiene & Code-Act Pipeline Test Suite (TC-EDA-012 .. TC-AGT-016)."""

from pathlib import Path

import pandas as pd
import pytest

from ba_agent.agents.code_act_pipeline import (
    AnalysisPlan,
    CodeActBusinessAgent,
    TableInputSpec,
)
from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.domain.multi_industry import generate_all_synthetic_benchmarks
from ba_agent.eda.data_hygiene import (
    generate_dirty_omniretail_benchmark,
    load_compliant_business_table,
    profile_and_clean_dataset,
)


def test_tc_eda_012_dirty_orders_cleaning_and_closure() -> None:
    """TC-EDA-012: Clean 1,200-row dirty orders ledger and verify exact row accounting closure."""
    raw_df, prov, gt = generate_dirty_omniretail_benchmark(seed=42)
    assert prov.pii_scan_passed is True
    assert len(raw_df) == gt["raw_rows"] == 1200

    clean_df, report = profile_and_clean_dataset(
        raw_df,
        dataset_id="SYNTH_DIRTY_ORDERS_V2",
        primary_key="order_id",
        non_negative_cols=("quantity", "gross_amount", "net_amount"),
        date_cols=("order_date",),
        iqr_outlier_cols=("net_amount",),
    )
    assert report.accounting_closed is True
    assert report.duplicate_pk_removed == gt["duplicate_pk_removed"] == 35
    assert report.null_critical_removed == gt["null_critical_removed"] == 12
    assert report.negative_anomalies_removed == gt["negative_anomalies_removed"] == 18
    assert report.clean_rows == len(clean_df) == gt["expected_clean_rows"] == 1135
    assert report.iqr_outliers_flagged >= gt["injected_group_outliers"]


def test_tc_eda_013_multiformat_csv_parquet_loader_and_pii_gate(tmp_path: Path) -> None:
    """TC-EDA-013: Load CSV & Parquet cleanly with provenance, and block CSV containing PII."""
    datasets, _ = generate_all_synthetic_benchmarks(seed=42)
    ecom_df = datasets["SYNTH_ECOM_CHANNELS_V1"]

    csv_file = tmp_path / "ecom_channels.csv"
    pq_file = tmp_path / "ecom_channels.parquet"
    ecom_df.to_csv(csv_file, index=False)
    ecom_df.to_parquet(pq_file, index=False)

    loaded_csv, prov_csv = load_compliant_business_table(
        csv_file,
        dataset_id="CSV_ECOM_TEST",
        industry_domain="E-Commerce",
        source_category="Class-S: Synthetic CSV",
        source_description="Temporary CSV format verification",
        time_span="2026-11",
        acquisition_method="pytest tmp_path CSV export",
    )
    loaded_pq, prov_pq = load_compliant_business_table(
        pq_file,
        dataset_id="PARQUET_ECOM_TEST",
        industry_domain="E-Commerce",
        source_category="Class-S: Synthetic Parquet",
        source_description="Temporary Parquet format verification",
        time_span="2026-11",
        acquisition_method="pytest tmp_path Parquet export",
    )
    assert len(loaded_csv) == len(loaded_pq) == 6
    assert prov_csv.pii_scan_passed and prov_pq.pii_scan_passed

    # Verify dirty CSV with unmasked email is hard-blocked at ingestion
    dirty_csv = tmp_path / "leaked_pii.csv"
    pd.DataFrame({"id": [1], "contact": ["zhangsan@company.com"]}).to_csv(dirty_csv, index=False)
    with pytest.raises(PIIComplianceError, match="ZERO-PII REDLINE BLOCKED"):
        load_compliant_business_table(
            dirty_csv,
            dataset_id="DIRTY_CSV",
            industry_domain="Retail",
            source_category="Invalid",
            source_description="PII rejection test",
            time_span="2026",
            acquisition_method="pytest negative test",
        )


def test_tc_agt_014_code_act_self_healing_recovery_loop() -> None:
    """TC-AGT-014: Recover from Attempt 1 KeyError via Traceback feedback on Attempt 2."""
    raw_df, _, _ = generate_dirty_omniretail_benchmark(seed=42)

    def simulated_self_healing_coder(
        question: str,
        plan: AnalysisPlan,
        schemas: dict[str, list[str]],
        error_feedback: str | None,
        attempt: int,
    ) -> str:
        _ = (question, plan, schemas)
        if attempt == 1:
            assert error_feedback is None
            # Deliberate bug: wrong column name `non_existent_net_sales`
            return "```python\ntotal = orders_q3['non_existent_net_sales'].sum()\n```"
        # Attempt 2 inspects error_feedback and fixes column name to `net_amount`
        assert error_feedback is not None and "KeyError" in error_feedback
        return (
            "```python\n"
            "gross_v = round(float(orders_q3['gross_amount'].sum()), 2)\n"
            "net_v = round(float(orders_q3['net_amount'].sum()), 2)\n"
            "ANALYSIS_METRICS = {'clean_orders': int(len(orders_q3)), 'gross_gmv': gross_v, 'net_revenue': net_v}\n"
            "print(f'Recovered net_revenue={net_v}')\n"
            "```"
        )

    agent = CodeActBusinessAgent(code_generator=simulated_self_healing_coder)
    result = agent.analyze(
        question="分析三季度全渠道门店净营收与清洗后有效订单规模",
        tables=[
            TableInputSpec(
                table_name="orders_q3",
                source=raw_df,
                industry_domain="Chain Retail",
                source_category="Class-S: Synthetic",
                source_description="1,200-row dirty orders benchmark",
                time_span="2026-Q3",
                acquisition_method="generate_dirty_omniretail_benchmark(seed=42)",
                primary_key="order_id",
                non_negative_cols=("quantity", "gross_amount", "net_amount"),
                date_cols=("order_date",),
            )
        ],
    )
    assert result.used_self_healing is True
    assert len(result.code_attempts) == 2
    assert result.code_attempts[0].success is False
    assert result.code_attempts[0].error_type == "KeyError"
    assert result.code_attempts[1].success is True
    assert result.computed_metrics["clean_orders"] == 1135
    assert result.audit_report.verdict == "AUDIT_PASSED"


def test_tc_agt_015_security_violation_aborts_without_retry() -> None:
    """TC-AGT-015: AST SandboxSecurityError halts immediately on Attempt 1 with AUDIT_REJECTED."""
    datasets, _ = generate_all_synthetic_benchmarks(seed=42)

    def malicious_coder(
        question: str,
        plan: AnalysisPlan,
        schemas: dict[str, list[str]],
        error_feedback: str | None,
        attempt: int,
    ) -> str:
        _ = (question, plan, schemas, error_feedback, attempt)
        return "```python\nimport subprocess\nsubprocess.run(['whoami'])\n```"

    agent = CodeActBusinessAgent(code_generator=malicious_coder)
    result = agent.analyze(
        question="测试恶意系统调用拦截",
        tables=[
            TableInputSpec(
                table_name="ecom_tbl",
                source=datasets["SYNTH_ECOM_CHANNELS_V1"],
                industry_domain="E-Commerce",
                source_category="Class-S: Synthetic",
                source_description="6-channel e-commerce summary",
                time_span="2026-11",
                acquisition_method="generate_all_synthetic_benchmarks(seed=42)",
            )
        ],
    )
    assert len(result.code_attempts) == 1
    assert result.code_attempts[0].error_type == "SandboxSecurityError"
    assert result.used_self_healing is False
    assert result.audit_report.verdict == "AUDIT_REJECTED"


def test_tc_agt_016_end_to_end_pipeline_report_and_provenance() -> None:
    """TC-AGT-016: Full 5-stage default Code-Act pipeline over dirty orders & e-commerce tables."""
    raw_orders, _, _ = generate_dirty_omniretail_benchmark(seed=42)
    datasets, _ = generate_all_synthetic_benchmarks(seed=42)

    agent = CodeActBusinessAgent()

    res_retail = agent.analyze(
        question="清洗并拆解2026年Q3门店订单各区域与渠道的净实收贡献及补贴率",
        tables=[
            TableInputSpec(
                table_name="orders_q3",
                source=raw_orders,
                industry_domain="连锁零售与餐饮",
                source_category="Class-S: Programmatic Synthetic (seed=42)",
                source_description="1,200行含噪订单流水",
                time_span="2026-Q3",
                acquisition_method="generate_dirty_omniretail_benchmark(seed=42)",
                primary_key="order_id",
                non_negative_cols=("quantity", "gross_amount", "net_amount"),
                date_cols=("order_date",),
                iqr_outlier_cols=("net_amount",),
            )
        ],
    )
    assert res_retail.audit_report.verdict == "AUDIT_PASSED"
    assert res_retail.computed_metrics["clean_verified_orders"] == 1135
    assert "自动化数据体检与清洗对账明细" in res_retail.executive_report_markdown
    assert "Zero-PII 合规声明" in res_retail.executive_report_markdown

    res_ecom = agent.analyze(
        question="评估电商各投流渠道在剔除退货率后的净实收ROAS与边际贡献排名",
        tables=[
            TableInputSpec(
                table_name="ecom_channels",
                source=datasets["SYNTH_ECOM_CHANNELS_V1"],
                industry_domain="平台电商全渠道增长",
                source_category="Class-S: Programmatic Synthetic (seed=42)",
                source_description="6大电商投放渠道月度汇总",
                time_span="2026-11",
                acquisition_method="generate_all_synthetic_benchmarks(seed=42)",
                primary_key="channel",
                non_negative_cols=("gross_gmv", "ad_spend"),
            )
        ],
    )
    assert res_ecom.audit_report.verdict == "AUDIT_PASSED"
    assert res_ecom.computed_metrics["evaluated_channels"] == 6
    assert res_ecom.computed_metrics["gross_gmv"] > res_ecom.computed_metrics["net_revenue"]
