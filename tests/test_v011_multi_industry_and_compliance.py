"""v0.1.1 Multi-Industry Analytics & Zero-PII Compliance Test Suite (TC-PII-006 .. TC-FIN-011)."""

import pandas as pd
import pytest

from ba_agent.compliance.privacy_guard import (
    PIIComplianceError,
    anonymize_identifier,
    scan_dataframe_for_pii,
)
from ba_agent.domain.multi_industry import (
    compute_dcf_valuation,
    compute_ecommerce_channel_metrics,
    compute_manufacturing_cvp_and_ccc,
    compute_saas_arr_metrics,
    generate_all_synthetic_benchmarks,
)


def test_tc_pii_006_blocks_unmasked_private_data_and_allows_hashed() -> None:
    """TC-PII-006: Strictly block plaintext phone/ID/email and allow SHA-256 anonymized IDs."""
    dirty_df = pd.DataFrame(
        {
            "order_id": ["ORD-1", "ORD-2"],
            "customer_mobile": ["13812345678", "13987654321"],
            "amount": [19.9, 29.9],
        }
    )
    with pytest.raises(PIIComplianceError, match="ZERO-PII REDLINE BLOCKED"):
        scan_dataframe_for_pii(dirty_df, dataset_id="dirty_customer_orders")

    clean_df = pd.DataFrame(
        {
            "order_id": ["ORD-1", "ORD-2"],
            "customer_mobile": [
                anonymize_identifier("13812345678"),
                anonymize_identifier("13987654321"),
            ],
            "amount": [19.9, 29.9],
        }
    )
    assert scan_dataframe_for_pii(clean_df, dataset_id="anonymized_orders") is True


def test_tc_prov_007_synthetic_benchmarks_provenance_and_scale() -> None:
    """TC-PROV-007: Verify all synthetic multi-industry datasets pass PII audit & log scale."""
    datasets, provenance = generate_all_synthetic_benchmarks(seed=42)
    assert len(datasets) == 3
    assert len(provenance) == 3
    for rec in provenance:
        assert rec.pii_scan_passed is True
        assert rec.row_count > 0
        assert rec.column_count >= 5
        assert rec.memory_bytes > 0
        assert "Class-S" in rec.source_category


def test_tc_ecom_008_return_adjusted_net_roas_funnel() -> None:
    """TC-ECOM-008: Reveal high-return live-streaming trap via Net Realized ROAS & Contribution."""
    datasets, _ = generate_all_synthetic_benchmarks(seed=42)
    res = compute_ecommerce_channel_metrics(datasets["SYNTH_ECOM_CHANNELS_V1"])
    live_row = res[res["channel"] == "ShortVideo_Live"].iloc[0]
    # Gross ROAS looks high (4.67), but 38% return rate drops Net ROAS to 2.89 and net contribution > 0 check
    assert live_row["gross_roas"] == 4.67
    assert live_row["net_realized_roas"] == 2.89
    assert live_row["net_contribution_profit"] == 212880.0


def test_tc_saas_009_arr_waterfall_ndr_and_rule_of_40() -> None:
    """TC-SAAS-009: Verify SaaS ARR closure, NDR > 100%, GDR <= 100%, Rule of 40 & Magic Number."""
    report = compute_saas_arr_metrics(
        starting_arr=10_000_000.0,
        new_arr=1_800_000.0,
        expansion_arr=1_500_000.0,
        contraction_arr=400_000.0,
        churned_arr=600_000.0,
        prior_quarter_sm_spend=2_000_000.0,
        yoy_revenue_growth_pct=28.5,
        fcf_margin_pct=16.0,
    )
    assert report.net_new_arr == 2_300_000.0
    assert report.ending_arr == 12_300_000.0
    assert report.ndr_pct == 105.0
    assert report.gdr_pct == 90.0
    assert report.rule_of_40_score == 44.5
    assert report.magic_number == 1.15


def test_tc_mfg_010_cvp_breakeven_and_cash_conversion_cycle() -> None:
    """TC-MFG-010: Verify Manufacturing CVP break-even, safety margin, and DIO/DSO/DPO/CCC."""
    report = compute_manufacturing_cvp_and_ccc(
        units_sold=50_000,
        unit_price=120.0,
        unit_variable_cost=72.0,
        fixed_overhead=1_440_000.0,
        avg_inventory=600_000.0,
        avg_accounts_receivable=750_000.0,
        avg_accounts_payable=480_000.0,
    )
    assert report.unit_contribution_margin == 48.0
    assert report.contribution_margin_ratio_pct == 40.0
    assert report.breakeven_units == 30_000.0
    assert report.margin_of_safety_pct == 40.0
    assert report.operating_profit == 960_000.0
    # CCC = DIO + DSO - DPO
    assert round(report.dio_days + report.dso_days - report.dpo_days, 2) == report.cash_conversion_cycle_days


def test_tc_fin_011_corporate_dcf_and_npv_valuation() -> None:
    """TC-FIN-011: Verify 5-year DCF enterprise value, Gordon terminal value, and positive NPV."""
    report = compute_dcf_valuation(
        initial_investment=5_000_000.0,
        projected_fcfs=[1_100_000.0, 1_350_000.0, 1_600_000.0, 1_850_000.0, 2_100_000.0],
        wacc=0.10,
        terminal_growth_rate=0.03,
    )
    assert report.pv_explicit_fcfs == 5_875_004.76
    assert report.terminal_value_undiscounted == 30_900_000.0
    assert report.enterprise_value == 25_061_477.11
    assert report.npv == 20_061_477.11
