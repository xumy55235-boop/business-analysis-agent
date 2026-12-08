"""v0.1.0 Foundation & Chain-Retail Domain Test Suite (TC-SYS-001 .. TC-RETAIL-005)."""

import pandas as pd
import pytest

from ba_agent.config import AgentSettings
from ba_agent.domain.chain_retail import (
    compute_sssg_decomposition,
    compute_store_unit_economics,
)
from ba_agent.prompts.loader import PromptRegistry
from ba_agent.sandbox.executor import StatefulCodeSandbox


def test_tc_sys_001_gemini4_config_guardrails() -> None:
    """TC-SYS-001: Verify Gemini 4 model defaults and rejection of deprecated 1.5/2.0/2.5 models."""
    settings = AgentSettings()
    assert settings.gemini_planner_model == "gemini-4-carbon"
    assert settings.gemini_coder_model == "gemini-4-argon"
    assert settings.gemini_fast_model == "gemini-4-hydrogen"

    with pytest.raises(ValueError, match="Deprecated Gemini model"):
        AgentSettings(GEMINI_CODER_MODEL="gemini-2.5-flash")


def test_tc_prompt_002_all_role_prompts_valid() -> None:
    """TC-PROMPT-002: Verify all 5 multi-agent YAML prompts load with version 0.1.0 & hashes."""
    registry = PromptRegistry()
    prompts = registry.load_all()
    assert set(prompts.keys()) == set(PromptRegistry.REQUIRED_ROLES)
    for role, spec in prompts.items():
        assert spec.version.startswith("0.") or spec.version.startswith("1.")
        assert spec.role == role
        assert len(spec.sha256) == 16
        assert len(spec.system_instruction) > 100


def test_tc_sandbox_003_stateful_execution_and_security() -> None:
    """TC-SANDBOX-003: Verify multi-turn variable persistence, DuckDB SQL, and AST blocking."""
    sandbox = StatefulCodeSandbox()
    try:
        r1 = sandbox.execute(
            "import pandas as pd\n"
            "df_sales = pd.DataFrame({'city': ['Shanghai', 'Beijing'], 'cups': [620, 540]})\n"
            "print(int(df_sales['cups'].sum()))"
        )
        assert r1.success is True
        assert r1.stdout.strip() == "1160"

        # Turn 2 reuses df_sales in memory via DuckDB SQL
        r2 = sandbox.execute(
            "res = duckdb_conn.execute('SELECT AVG(cups) AS avg_cups FROM df_sales').df()\n"
            "float(res['avg_cups'].iloc[0])"
        )
        assert r2.success is True
        assert r2.result_repr == "580.0"

        # Turn 3 verifies AST security blocks dangerous system calls
        r3 = sandbox.execute("import subprocess\nsubprocess.run(['whoami'])")
        assert r3.success is False
        assert r3.error_type == "SandboxSecurityError"
    finally:
        sandbox.close()


def test_tc_retail_004_luckin_store_unit_economics() -> None:
    """TC-RETAIL-004: Verify coffee store monthly P&L, 9.9-coupon subsidy, break-even & payback."""
    report = compute_store_unit_economics(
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
    assert report.monthly_cups == 14400.0
    assert report.monthly_net_revenue == 165600.0
    assert report.coupon_subsidy_rate == 36.11
    assert report.monthly_gross_profit == 89280.0
    assert report.monthly_operating_profit == 29780.0
    assert report.store_operating_margin_pct == 17.98
    assert report.daily_breakeven_cups == 319.89
    assert report.capex_payback_months == 11.75


def test_tc_retail_005_sssg_volume_price_decomposition() -> None:
    """TC-RETAIL-005: Verify SSSG isolates mature stores (>=12m) and decomposes Volume vs ASP."""
    df = pd.DataFrame(
        [
            # Mature stores (>= 12 months)
            {"store_id": "SH-001", "tenure_months": 24, "cups_prev": 15000, "net_rev_prev": 195000.0, "cups_curr": 17250, "net_rev_curr": 198375.0},
            {"store_id": "SH-002", "tenure_months": 15, "cups_prev": 12000, "net_rev_prev": 156000.0, "cups_curr": 13800, "net_rev_curr": 158700.0},
            # Newly opened store (< 12 months) — must be excluded from SSSG
            {"store_id": "SH-099", "tenure_months": 4, "cups_prev": 0, "net_rev_prev": 0.0, "cups_curr": 11000, "net_rev_curr": 121000.0},
        ]
    )
    res = compute_sssg_decomposition(df, min_tenure_months=12)
    assert res["mature_store_count"] == 2
    assert res["new_store_count"] == 1
    assert res["new_store_rev_curr"] == 121000.0
    # Volume grew +15.0% (27000 -> 31050), ASP dropped from 13.0 to 11.5 (-11.54%), net SSSG = +1.73%
    assert res["volume_contribution_pct"] == 15.0
    assert res["asp_contribution_pct"] == -11.54
    assert res["sssg_pct"] == 1.73
    # Verify accounting closure: volume + asp + interaction == sssg_pct
    closure = round(
        float(res["volume_contribution_pct"])
        + float(res["asp_contribution_pct"])
        + float(res["interaction_pct"]),
        2,
    )
    assert closure == res["sssg_pct"]
