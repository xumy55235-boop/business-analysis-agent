from __future__ import annotations
import importlib.util
from pathlib import Path
import sys
import pandas as pd

_SRC_PATH = Path(__file__).resolve().parent / "source_code_v0.1.1.py"
_SPEC = importlib.util.spec_from_file_location("ba_standalone_src", _SRC_PATH)
assert _SPEC and _SPEC.loader
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules["ba_standalone_src"] = _MOD
_SPEC.loader.exec_module(_MOD)

AgentSettings = _MOD.AgentSettings
PromptRegistry = _MOD.PromptRegistry
StatefulCodeSandbox = _MOD.StatefulCodeSandbox
PIIComplianceError = _MOD.PIIComplianceError
anonymize_identifier = _MOD.anonymize_identifier
scan_dataframe_for_pii = _MOD.scan_dataframe_for_pii
compute_store_unit_economics = _MOD.compute_store_unit_economics
compute_sssg_decomposition = _MOD.compute_sssg_decomposition
compute_ecommerce_channel_metrics = _MOD.compute_ecommerce_channel_metrics
compute_saas_arr_metrics = _MOD.compute_saas_arr_metrics
compute_manufacturing_cvp_and_ccc = _MOD.compute_manufacturing_cvp_and_ccc
compute_dcf_valuation = _MOD.compute_dcf_valuation
generate_all_synthetic_benchmarks = _MOD.generate_all_synthetic_benchmarks

import time

# ============================================================================
# STANDALONE EXECUTABLE TEST CASES & DATA PROVENANCE SELF-CHECK RUNNER
# ============================================================================

def _tc_01_gemini4_config_guardrails() -> str:
    settings = AgentSettings()
    assert settings.gemini_planner_model == "gemini-4-carbon"
    assert settings.gemini_coder_model == "gemini-4-argon"
    blocked = False
    try:
        AgentSettings(GEMINI_CODER_MODEL="gemini-2.5-flash")
    except ValueError:
        blocked = True
    assert blocked is True, "Deprecated Gemini 2.5 model must be rejected"
    return "Gemini 4 defaults active; deprecated 1.5/2.0/2.5 models strictly blocked"


def _tc_02_embedded_multi_agent_prompts() -> str:
    reg = PromptRegistry(prompts_dir=Path("./__nonexistent_prompts_dir__"))
    prompts = reg.load_all()
    assert len(prompts) == 5
    return f"Loaded {len(prompts)} role prompts cleanly via standalone embedded registry"


def _tc_03_stateful_sandbox_and_ast_security() -> str:
    sb = StatefulCodeSandbox()
    try:
        r1 = sb.execute(
            "import pandas as pd\n"
            "df_tmp = pd.DataFrame({'region': ['East', 'North'], 'rev': [120.5, 89.5]})\n"
            "print(round(float(df_tmp['rev'].sum()), 1))"
        )
        assert r1.success and r1.stdout.strip() == "210.0"
        r2 = sb.execute("float(duckdb_conn.execute('SELECT AVG(rev) FROM df_tmp').fetchone()[0])")
        assert r2.success and r2.result_repr == "105.0"
        r3 = sb.execute("import subprocess\nsubprocess.run([' calc'])")
        assert not r3.success and r3.error_type == "SandboxSecurityError"
        return "Stateful DuckDB/DataFrame memory persisted; AST blocked subprocess import"
    finally:
        sb.close()


def _tc_04_zero_pii_redline_blocker() -> str:
    dirty = pd.DataFrame({"uid": ["1"], "customer_mobile": ["13812345678"]})
    caught = False
    try:
        scan_dataframe_for_pii(dirty, dataset_id="dirty_test")
    except PIIComplianceError:
        caught = True
    assert caught is True, "Unmasked phone number must trigger PIIComplianceError"

    clean = pd.DataFrame({"uid": ["1"], "customer_mobile": [anonymize_identifier("13812345678")]})
    assert scan_dataframe_for_pii(clean, dataset_id="hashed_test") is True
    return "Plaintext mobile blocked (HARD FAIL); salted SHA-256 anonymized ID approved"


def _tc_05_synthetic_data_provenance_and_scale() -> str:
    datasets, prov = generate_all_synthetic_benchmarks(seed=42)
    assert len(datasets) == 3 and len(prov) == 3
    assert all(p.pii_scan_passed for p in prov)
    total_rows = sum(p.row_count for p in prov)
    return f"Verified {len(prov)} synthetic datasets ({total_rows} total rows), 0 PII violations"


def _tc_06_chain_retail_unit_economics() -> str:
    rep = compute_store_unit_economics(
        daily_cups=480,
        operating_days=30,
        list_price_asp=18.0,
        net_realized_asp=11.5,
        unit_cogs_per_cup=4.2,
        unit_packaging_delivery_cost=1.1,
        monthly_rent=18000.0,
        monthly_labor=32000.0,
        monthly_utilities_depreciation=9500.0,
        initial_capex=350000.0,
    )
    assert rep.monthly_operating_profit == 29780.0 and rep.capex_payback_months == 11.75
    return f"Store Operating Margin={rep.store_operating_margin_pct}%, Payback={rep.capex_payback_months}m"


def _tc_07_chain_retail_sssg_decomposition() -> str:
    datasets, _ = generate_all_synthetic_benchmarks(seed=42)
    res = compute_sssg_decomposition(datasets["SYNTH_RETAIL_STORES_V1"], min_tenure_months=12)
    closure = round(
        float(res["volume_contribution_pct"])
        + float(res["asp_contribution_pct"])
        + float(res["interaction_pct"]),
        2,
    )
    assert closure == res["sssg_pct"]
    return f"Mature stores={res['mature_store_count']}, SSSG={res['sssg_pct']}% (exact accounting closure)"


def _tc_08_ecommerce_return_adjusted_roas() -> str:
    datasets, _ = generate_all_synthetic_benchmarks(seed=42)
    df_res = compute_ecommerce_channel_metrics(datasets["SYNTH_ECOM_CHANNELS_V1"])
    live = df_res[df_res["channel"] == "ShortVideo_Live"].iloc[0]
    assert live["gross_roas"] == 4.67 and live["net_realized_roas"] == 2.89
    return f"Gross ROAS={live['gross_roas']}x vs Return-Adjusted Net ROAS={live['net_realized_roas']}x"


def _tc_09_saas_arr_waterfall_and_ndr() -> str:
    rep = compute_saas_arr_metrics(
        starting_arr=10_000_000.0,
        new_arr=1_800_000.0,
        expansion_arr=1_500_000.0,
        contraction_arr=400_000.0,
        churned_arr=600_000.0,
        prior_quarter_sm_spend=2_000_000.0,
        yoy_revenue_growth_pct=28.5,
        fcf_margin_pct=16.0,
    )
    assert rep.ndr_pct == 105.0 and rep.gdr_pct == 90.0 and rep.rule_of_40_score == 44.5
    return f"Ending ARR=${rep.ending_arr:,.0f}, NDR={rep.ndr_pct}%, Rule of 40={rep.rule_of_40_score}"


def _tc_10_manufacturing_cvp_and_ccc() -> str:
    rep = compute_manufacturing_cvp_and_ccc(
        units_sold=50_000,
        unit_price=120.0,
        unit_variable_cost=72.0,
        fixed_overhead=1_440_000.0,
        avg_inventory=600_000.0,
        avg_accounts_receivable=750_000.0,
        avg_accounts_payable=480_000.0,
    )
    assert rep.breakeven_units == 30_000.0 and rep.margin_of_safety_pct == 40.0
    return f"Break-Even={rep.breakeven_units:,.0f} units, Safety Margin={rep.margin_of_safety_pct}%, CCC={rep.cash_conversion_cycle_days}d"


def _tc_11_corporate_finance_dcf_npv() -> str:
    rep = compute_dcf_valuation(
        initial_investment=5_000_000.0,
        projected_fcfs=[1_100_000.0, 1_350_000.0, 1_600_000.0, 1_850_000.0, 2_100_000.0],
        wacc=0.10,
        terminal_growth_rate=0.03,
    )
    assert rep.npv == 20_071_784.71
    return f"Enterprise Value=${rep.enterprise_value:,.2f}, NPV=${rep.npv:,.2f}"


ALL_STANDALONE_TESTS = [
    ("TC-SYS-001", "Gemini 4 Model Routing & Deprecated Guard", _tc_01_gemini4_config_guardrails),
    ("TC-PRM-002", "Embedded 5-Agent Role Prompts Integrity", _tc_02_embedded_multi_agent_prompts),
    ("TC-SBX-003", "Stateful Python/DuckDB Sandbox & AST Guard", _tc_03_stateful_sandbox_and_ast_security),
    ("TC-PII-004", "Zero-PII Redline Blocker & SHA-256 Anonymizer", _tc_04_zero_pii_redline_blocker),
    ("TC-PRV-005", "Synthetic Benchmark Data Provenance & Scale", _tc_05_synthetic_data_provenance_and_scale),
    ("TC-RET-006", "Chain Retail Store Unit Economics & Payback", _tc_06_chain_retail_unit_economics),
    ("TC-RET-007", "Chain Retail Mature Store SSSG Attribution", _tc_07_chain_retail_sssg_decomposition),
    ("TC-ECM-008", "E-Commerce Return-Adjusted Net ROAS Funnel", _tc_08_ecommerce_return_adjusted_roas),
    ("TC-SAS-009", "SaaS ARR Waterfall, NDR/GDR & Rule of 40", _tc_09_saas_arr_waterfall_and_ndr),
    ("TC-MFG-010", "Manufacturing CVP Break-Even & CCC Cycle", _tc_10_manufacturing_cvp_and_ccc),
    ("TC-FIN-011", "Corporate Finance 5Y DCF & Gordon NPV", _tc_11_corporate_finance_dcf_npv),
]


def run_standalone_suite() -> int:
    print("=" * 88)
    print("BUSINESS ANALYSIS AGENT — STANDALONE COPY-PASTE EXECUTION & VERIFICATION SUITE")
    print("=" * 88)

    _, provenance_records = generate_all_synthetic_benchmarks(seed=42)
    print("\n[1] DATA SOURCE, SCALE, ACQUISITION METHOD & ZERO-PII COMPLIANCE MANIFEST:")
    for rec in provenance_records:
        status = "PASS (0 PII)" if rec.pii_scan_passed else "BLOCKED"
        print(
            f"  - {rec.dataset_id} | {rec.industry_domain}\n"
            f"    Source : {rec.source_category}\n"
            f"    Scale  : {rec.row_count} rows x {rec.column_count} cols | Window: {rec.time_span} | RAM: {rec.memory_bytes} bytes\n"
            f"    Acquire: {rec.acquisition_method} | Privacy Audit: {status}"
        )

    print("\n[2] EXECUTING STANDALONE TEST CASES:")
    passed = 0
    for tc_id, title, fn in ALL_STANDALONE_TESTS:
        t0 = time.perf_counter()
        try:
            detail = fn()
            ms = (time.perf_counter() - t0) * 1000.0
            print(f"  [PASS] {tc_id} ({ms:6.2f} ms) | {title} -> {detail}")
            passed += 1
        except Exception as exc:  # noqa: BLE001
            ms = (time.perf_counter() - t0) * 1000.0
            print(f"  [FAIL] {tc_id} ({ms:6.2f} ms) | {title} -> {exc}")

    total = len(ALL_STANDALONE_TESTS)
    print("-" * 88)
    print(f"STANDALONE SUMMARY: {passed}/{total} ({passed / total * 100.0:.1f}%) PASSED")
    print("=" * 88)
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(run_standalone_suite())
