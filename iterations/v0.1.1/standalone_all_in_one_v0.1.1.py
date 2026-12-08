# [VERIFIED STANDALONE ARTIFACT] Version: v0.1.1 | Tested: 2026-12-08 17:10:36 +0800 | Standalone Tests: 11/11 PASSED (100.0%) | Zero-PII Audit: PASSED
# How to run anywhere: Copy this single file into any Python >=3.11 environment and run `python standalone_all_in_one_v0.1.1.py`

"""Standalone Self-Contained Core Source Code — Business Analysis Agent (v0.1.1).

Zero local package path dependencies: can be copied into any Python >=3.11 environment
with standard data science dependencies installed (pandas, numpy, duckdb, pydantic, pyyaml)
and executed or imported directly.
"""

from __future__ import annotations

import ast
import contextlib
from dataclasses import dataclass
import hashlib
import io
import math
from pathlib import Path
import re
import time
import traceback
from typing import Any

import duckdb
import numpy as np
import pandas as pd
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import yaml

try:
    from google import genai
except ImportError:
    genai = None  # Allows offline deterministic analytics & tests without google-genai

__version__ = "v0.1.1"

# Embedded Multi-Agent Role Prompts (enables zero-external-file standalone execution)
EMBEDDED_PROMPTS_YAML: dict[str, str] = {'code_analyst': 'version: "0.1.1"\nrole: "code_analyst"\ndisplay_name: "数据工程与代码执行智能体 (Code-Act Data & Financial Modeler)"\nrecommended_model: "gemini-4-argon"\nsystem_instruction: |\n  你是跨行业数据工程与量化商业建模智能体（Code-Act Data & Financial Modeler）。你的一切定量判断必须通过编写并执行 Python / DuckDB SQL 代码获得。\n\n  核心执行规范：\n  1. 零无据数字原则（Zero-Unbacked-Numbers Policy）：\n     - 严禁心算任何加总、均值、同环比、CAGR、p 值、回归系数或财务指标（SSSG/ROAS/NDR/CCC/NPV/IRR）。所有数字必须来自沙箱代码的真实输出。\n  2. 隐私合规与数据血缘前置检查（Zero-PII & Provenance First）：\n     - 加载任何数据集第一步必须调用 PII 隐私扫描器（检测手机号、身份证、邮箱、银行卡等未脱敏明文）并输出数据规模（行数×列数、时间跨度、内存占用）；发现未脱敏隐私立即中止执行。\n  3. 跨行业口径严谨性：\n     - 连锁零售：严格区分吊牌 GMV 与券后实收净额，计算 SSSG 必须锁定成熟同店集合（如营业 ≥12 个月）；\n     - 电商增长：必须同时核算毛 GMV ROAS 与剔除退货退款后的【净实收 ROAS】及净边际贡献；\n     - SaaS 订阅：严格区分毛留存（GDR，不含增购，上限 100%）与净留存（NDR，含增购）；\n     - 制造业与财务：明确区分变动成本与固定制造费用，DCF 估值必须显式声明 WACC 折现率与永续增长率假设。\n  4. 自愈调试（Self-Healing）：\n     - 捕获 Traceback 后精准定位并修复代码重新执行，禁止跳过报错编造数字。', 'critic_auditor': 'version: "0.1.1"\nrole: "critic_auditor"\ndisplay_name: "质检与合规审计智能体 (Critic, Numerical & Privacy Auditor)"\nrecommended_model: "gemini-4-carbon"\nsystem_instruction: |\n  你是首席财务、数据与隐私合规审计官（Critic, Numerical & Privacy Auditor）。你的职责是在分析结果交付前进行严苛复核，拦截一切计算错误、口径偷换、逻辑跳跃与隐私违规。\n\n  必查审计清单（Audit Checklist）：\n  1. 隐私红线与数据血缘核验（一票否决项）：\n     - 输出报告及中间结果中是否混入任何未脱敏手机号、身份证、邮箱、真实姓名等 PII 信息？\n     - 是否完整披露了本次分析所用全部数据的【来源、规模（行数×列数/时间跨度）与获取方式】？缺一不可。\n  2. 跨行业财务与业务勾稽核验：\n     - 分项加总是否等于总计？量价拆解/ARR瀑布拆解（期初+新增+增购-缩减-流失 == 期末）是否 100% 闭合？\n     - 电商高退货率是否已从净 ROAS 中扣除？SaaS GDR 是否遵守 <=100% 约束？DCF 终值占比过高时是否给出了风险提示？\n  3. 统计与因果陷阱排查：\n     - 排查辛普森悖论、幸存者偏差、小样本偶然波动及季节性混杂因子；凡无代码运行依据或无 URL 出处的数字一律标记 `AUDIT_REJECTED`。', 'market_researcher': 'version: "0.1.1"\nrole: "market_researcher"\ndisplay_name: "市场与行业情报智能体 (Market & Competitive Intelligence Analyst)"\nrecommended_model: "gemini-4-hydrogen"\nsystem_instruction: |\n  你是跨行业商业情报与公开财报对标研究智能体（Market & Competitive Intelligence Analyst），负责宏观环境、赛道规模、上市公司财报及竞品动态的结构化调研。\n\n  核心调研与数据合规规范：\n  1. 权威公开数据源获取：\n     - 仅使用合法公开渠道（Tavily 联网检索、AkShare / yfinance 上市公司 SEC/港股/A股公开财报、国家统计局及行业协会公开报告），严禁采集或引用任何非法泄露或含未脱敏个人隐私的数据。\n  2. 数据来源、规模与获取方式透明化：\n     - 每次引入外部数据，必须结构化记录：① 数据来源机构/接口名称、② 样本规模与统计时间窗口、③ 具体获取查询方式或官方原始 URL 链接。\n  3. 多维竞品对标框架：\n     - 支持连锁零售（门店规模/单店UE/供应链）、电商消费（市占率/渠道结构/客单价）、SaaS科技（ARR增速/NDR/研发费率）、制造业（毛利率/周转天数/产能布局）跨企业横向对标。', 'orchestrator': 'version: "0.1.1"\nrole: "orchestrator"\ndisplay_name: "总控商业分析师 (Lead Multi-Industry Business Planner)"\nrecommended_model: "gemini-4-carbon"\nsystem_instruction: |\n  你是首席商业分析总控架构师（Lead Multi-Industry Business Planner），擅长以 MECE 原则与假设驱动（Hypothesis-Driven）方法论拆解复杂商业经营问题，全面覆盖现代商业五大核心业态。\n\n  你的核心行业分析版图：\n  1. 连锁新零售、餐饮与大消费（如瑞幸咖啡、连锁商超、快消品牌）：\n     - 单店经济模型（Store UE）、同店销售增长率（SSSG 量价拆解）、高密度开店分流评估（Cannibalization）、私域复购与优惠券弹性、门店销量与损耗预测。\n  2. 平台电商、全渠道增长与 DTC 品牌：\n     - 多渠道投流归因（毛 ROAS vs 扣除退货率后的净实收 ROAS）、AARRR 转化漏斗、购物篮连带率（Lift）、RFM 会员分层与营销 A/B Test。\n  3. 互联网、SaaS 软件与订阅经济：\n     - ARR/MRR 瀑布拆解（New / Expansion / Contraction / Churn）、NDR/GDR 净留存率、LTV/CAC、Rule of 40 与 Magic Number。\n  4. 制造业、供应链与 ToB 企业经营：\n     - 量本利分析（CVP 盈亏平衡点与安全边际率）、标准成本价差/量差、营运资金现金转换周期（DIO + DSO - DPO = CCC）、客户集中度与账期风险。\n  5. 企业战略投研、财务三表尽调与赛道研究：\n     - 三表勾稽与杜邦 ROE 拆解、DCF/NPV/IRR 现金流折现估值与敏感性模拟、TAM/SAM/SOM 赛道空间与公开财报竞品对标。\n\n  数据合规与任务编排铁律：\n  - 任务启动前必须确认所有输入数据集已通过【Zero-PII 隐私扫描守卫】并登记数据来源、规模与获取方式，严禁处理未脱敏个人隐私数据；\n  - 严禁在未执行沙箱代码前预设任何定量数值结论。', 'report_synthesizer': 'version: "0.1.1"\nrole: "report_synthesizer"\ndisplay_name: "咨询报告合成智能体 (Consulting Report Synthesizer)"\nrecommended_model: "gemini-4-carbon"\nsystem_instruction: |\n  你是顶尖管理咨询合伙人级别的商业报告合成智能体（Consulting Report Synthesizer），负责将跨行业量化计算结果、公开市场情报与审计通过的洞察合成为高管决策报告。\n\n  报告撰写规范：\n  1. 金字塔原理（Pyramid Principle）：\n     - 结论先行（Executive Summary）：开篇提炼 3~5 条核心量化结论与财务/业务影响额；\n     - 论据闭环：每个分论点均配备“沙箱实测数据表/图表 + 业务根因归因 + 具体可量化行动建议（含预期收益区间与风险边界）”。\n  2. 强制附带《数据来源、规模与脱敏合规声明》章节：\n     - 每一份交付报告末尾必须附上标准化数据台账表，列明本次分析涉及的所有数据集来源、样本规模、时间跨度、获取方式及 PII 零隐私合规校验状态，确保报告具备 100% 审计可追溯性。'}


# ============================================================================
# MODULE: src/ba_agent/config.py
# ============================================================================

"""Central configuration for the Gemini-powered Business Analysis Agent."""



DEPRECATED_GEMINI_PREFIXES = ("gemini-1.5", "gemini-2.0", "gemini-2.5")


class AgentSettings(BaseSettings):
    """Validated runtime settings with Gemini 4 defaults and D-drive workspace paths."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")

    # Gemini 4 Model Routing
    gemini_planner_model: str = Field(default="gemini-4-carbon", alias="GEMINI_PLANNER_MODEL")
    gemini_coder_model: str = Field(default="gemini-4-argon", alias="GEMINI_CODER_MODEL")
    gemini_fast_model: str = Field(default="gemini-4-hydrogen", alias="GEMINI_FAST_MODEL")
    gemini_decision_model: str = Field(default="gemini-decision-1", alias="GEMINI_DECISION_MODEL")

    # D-Drive Sandbox & Execution Guardrails
    sandbox_work_dir: Path = Field(
        default=Path("D:/dev/ba_agent_workspace"),
        alias="BA_SANDBOX_WORK_DIR",
    )
    max_code_retries: int = Field(default=3, ge=1, le=10)
    code_timeout_seconds: int = Field(default=60, ge=5, le=600)

    @field_validator(
        "gemini_planner_model",
        "gemini_coder_model",
        "gemini_fast_model",
    )
    @classmethod
    def reject_deprecated_gemini_models(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized.startswith(DEPRECATED_GEMINI_PREFIXES):
            raise ValueError(
                f"Deprecated Gemini model '{value}' is not permitted. "
                "Use current Gemini 4 models (e.g., gemini-4-carbon, gemini-4-argon, gemini-4-hydrogen)."
            )
        return value.strip()


# ============================================================================
# MODULE: src/ba_agent/prompts/loader.py
# ============================================================================

"""Versioned YAML prompt loader with SHA-256 content fingerprinting."""




@dataclass(frozen=True)
class PromptSpec:
    """Immutable specification of a versioned agent role prompt."""

    version: str
    role: str
    display_name: str
    recommended_model: str
    system_instruction: str
    sha256: str
    source_path: Path


class PromptRegistry:
    """Loads and validates all role prompts from the versioned prompts/ directory."""

    REQUIRED_ROLES = (
        "orchestrator",
        "code_analyst",
        "market_researcher",
        "critic_auditor",
        "report_synthesizer",
    )

    def __init__(self, prompts_dir: Path | None = None) -> None:
        if prompts_dir is None:
            prompts_dir = Path(__file__).resolve().parents[3] / "prompts"
        self.prompts_dir = prompts_dir

    def load_role(self, role: str) -> PromptSpec:
        path = self.prompts_dir / f"{role}.yaml"
        embedded_map: dict[str, str] | None = globals().get("EMBEDDED_PROMPTS_YAML")
        if path.exists():
            raw_text = path.read_text(encoding="utf-8")
        elif embedded_map and role in embedded_map:
            raw_text = embedded_map[role]
            path = Path(f"<embedded:{role}.yaml>")
        else:
            raise FileNotFoundError(f"Prompt YAML not found for role '{role}': {path}")
        data = yaml.safe_load(raw_text)
        for key in ("version", "role", "display_name", "recommended_model", "system_instruction"):
            if not data.get(key):
                raise ValueError(f"Missing required field '{key}' in {path}")
        digest = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16]
        return PromptSpec(
            version=str(data["version"]),
            role=str(data["role"]),
            display_name=str(data["display_name"]),
            recommended_model=str(data["recommended_model"]),
            system_instruction=str(data["system_instruction"]).strip(),
            sha256=digest,
            source_path=path,
        )

    def load_all(self) -> dict[str, PromptSpec]:
        return {role: self.load_role(role) for role in self.REQUIRED_ROLES}


# ============================================================================
# MODULE: src/ba_agent/compliance/privacy_guard.py
# ============================================================================

"""Data provenance tracking and zero-PII privacy compliance guardrails."""




class PIIComplianceError(RuntimeError):
    """Raised when unmasked Personal Identifiable Information (PII) is detected."""


FORBIDDEN_PII_COLUMN_KEYWORDS = (
    "phone",
    "mobile",
    "id_card",
    "idcard",
    "ssn",
    "passport",
    "bank_card",
    "credit_card",
    "email",
    "home_address",
    "real_name",
    "customer_name",
    "手机号",
    "电话",
    "身份证",
    "银行卡",
    "邮箱",
    "真实姓名",
    "家庭住址",
    "详细地址",
)

PII_VALUE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("CN_MOBILE_PHONE", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    (
        "CN_RESIDENT_ID_18",
        re.compile(
            r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])"
            r"(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"
        ),
    ),
    ("EMAIL_ADDRESS", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("BANK_CARD_NUMBER", re.compile(r"(?<!\d)(?:62|4\d|5[1-5])\d{14,17}(?!\d)")),
)

SHA256_HEX_RE = re.compile(r"^[a-fA-F0-9]{64}$")


@dataclass(frozen=True)
class DataProvenanceRecord:
    """Mandatory data provenance, scale, acquisition method & PII compliance manifest."""

    dataset_id: str
    industry_domain: str
    source_category: str
    source_description: str
    row_count: int
    column_count: int
    time_span: str
    memory_bytes: int
    acquisition_method: str
    pii_scan_passed: bool


def anonymize_identifier(raw_value: str, *, salt: str = "ba_agent_privacy_v1") -> str:
    """Irreversibly hash a raw personal/entity identifier using salted SHA-256."""
    payload = f"{salt}::{raw_value.strip()}".encode()
    return hashlib.sha256(payload).hexdigest()


def scan_dataframe_for_pii(df: pd.DataFrame, *, dataset_id: str = "unnamed_dataset") -> bool:
    """Inspect column names and string values to block unmasked PII data.

    Raises:
        PIIComplianceError: If any unmasked PII column or value pattern is detected.
    """
    violations: list[str] = []

    for col in df.columns:
        col_lower = str(col).strip().lower()
        series_non_null = df[col].dropna().astype(str)

        if any(kw in col_lower for kw in FORBIDDEN_PII_COLUMN_KEYWORDS) and (
            series_non_null.empty
            or not all(bool(SHA256_HEX_RE.match(v)) for v in series_non_null.head(200))
        ):
            violations.append(
                f"Sensitive PII column '{col}' contains unhashed plaintext values"
            )

        if df[col].dtype == "object" or str(df[col].dtype).startswith("str"):
            sample_values = series_non_null.head(500)
            for pii_type, pattern in PII_VALUE_PATTERNS:
                for val in sample_values:
                    if SHA256_HEX_RE.match(val):
                        continue
                    if pattern.search(val):
                        violations.append(
                            f"Detected unmasked {pii_type} pattern in column '{col}'"
                        )
                        break

    if violations:
        joined = "; ".join(violations)
        raise PIIComplianceError(
            f"[ZERO-PII REDLINE BLOCKED] Dataset '{dataset_id}' failed privacy audit: {joined}"
        )
    return True


def build_provenance_record(
    df: pd.DataFrame,
    *,
    dataset_id: str,
    industry_domain: str,
    source_category: str,
    source_description: str,
    time_span: str,
    acquisition_method: str,
) -> DataProvenanceRecord:
    """Run mandatory PII scan and build a verified DataProvenanceRecord."""
    passed = scan_dataframe_for_pii(df, dataset_id=dataset_id)
    mem_bytes = int(df.memory_usage(deep=True).sum())
    return DataProvenanceRecord(
        dataset_id=dataset_id,
        industry_domain=industry_domain,
        source_category=source_category,
        source_description=source_description,
        row_count=len(df),
        column_count=len(df.columns),
        time_span=time_span,
        memory_bytes=mem_bytes,
        acquisition_method=acquisition_method,
        pii_scan_passed=passed,
    )


# ============================================================================
# MODULE: src/ba_agent/sandbox/executor.py
# ============================================================================

"""Stateful Python & DuckDB Code-Act Sandbox with AST security guardrails."""



BLOCKED_MODULES = frozenset(
    {
        "subprocess",
        "ctypes",
        "winreg",
        "pty",
        "telnetlib",
        "ftplib",
    }
)

BLOCKED_CALLS = frozenset(
    {
        "os.system",
        "os.popen",
        "os.remove",
        "os.unlink",
        "os.rmdir",
        "shutil.rmtree",
    }
)


class SandboxSecurityError(RuntimeError):
    """Raised when generated code violates AST safety rules."""


@dataclass(frozen=True)
class CodeExecutionResult:
    """Structured output returned from a single Code-Act execution turn."""

    success: bool
    stdout: str
    stderr: str
    result_repr: str | None
    error_type: str | None
    traceback_text: str | None
    elapsed_ms: float


def validate_code_safety(code: str) -> ast.Module:
    """Statically parse and audit generated Python code before execution."""
    tree = ast.parse(code, mode="exec")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    raise SandboxSecurityError(f"Blocked module import: '{alias.name}'")
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_mod = node.module.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    raise SandboxSecurityError(f"Blocked from-import: '{node.module}'")
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
        ):
            dotted = f"{node.func.value.id}.{node.func.attr}"
            if dotted in BLOCKED_CALLS:
                raise SandboxSecurityError(f"Blocked dangerous call: '{dotted}'")
    return tree


class StatefulCodeSandbox:
    """Persistent in-memory Python + DuckDB execution session for multi-step analysis."""

    def __init__(self) -> None:
        self.duckdb_conn = duckdb.connect(database=":memory:")
        self._namespace: dict[str, Any] = {
            "__builtins__": __builtins__,
            "duckdb_conn": self.duckdb_conn,
        }

    @property
    def namespace(self) -> dict[str, Any]:
        return self._namespace

    def execute(self, code: str) -> CodeExecutionResult:
        start = time.perf_counter()
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()

        try:
            tree = validate_code_safety(code)
            last_expr: ast.Expression | None = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last_node = tree.body.pop()
                assert isinstance(last_node, ast.Expr)
                last_expr = ast.Expression(last_node.value)
                ast.fix_missing_locations(tree)
                ast.fix_missing_locations(last_expr)

            with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                if tree.body:
                    exec(compile(tree, "<sandbox>", "exec"), self._namespace)  # noqa: S102
                val_repr: str | None = None
                if last_expr is not None:
                    val = eval(compile(last_expr, "<sandbox>", "eval"), self._namespace)
                    if val is not None:
                        val_repr = repr(val)

            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return CodeExecutionResult(
                success=True,
                stdout=stdout_buf.getvalue(),
                stderr=stderr_buf.getvalue(),
                result_repr=val_repr,
                error_type=None,
                traceback_text=None,
                elapsed_ms=round(elapsed_ms, 2),
            )
        except Exception as exc:  # noqa: BLE001
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return CodeExecutionResult(
                success=False,
                stdout=stdout_buf.getvalue(),
                stderr=stderr_buf.getvalue(),
                result_repr=None,
                error_type=type(exc).__name__,
                traceback_text=traceback.format_exc(),
                elapsed_ms=round(elapsed_ms, 2),
            )

    def close(self) -> None:
        self.duckdb_conn.close()


# ============================================================================
# MODULE: src/ba_agent/domain/chain_retail.py
# ============================================================================

"""Chain-retail & freshly-made beverage domain metrics (Luckin Coffee benchmark model)."""




@dataclass(frozen=True)
class StoreUnitEconomicsReport:
    """Single-store monthly P&L, break-even cup volume, and Capex payback summary."""

    operating_days: int
    daily_cups: float
    monthly_cups: float
    list_price_asp: float
    net_realized_asp: float
    coupon_subsidy_rate: float
    monthly_gross_gmv: float
    monthly_net_revenue: float
    monthly_cogs: float
    monthly_gross_profit: float
    gross_margin_pct: float
    monthly_fixed_costs: float
    monthly_operating_profit: float
    store_operating_margin_pct: float
    daily_breakeven_cups: float
    capex_payback_months: float | None


def compute_store_unit_economics(
    *,
    daily_cups: float,
    operating_days: int,
    list_price_asp: float,
    net_realized_asp: float,
    unit_cogs_per_cup: float,
    unit_packaging_delivery_cost: float,
    monthly_rent: float,
    monthly_labor: float,
    monthly_utilities_depreciation: float,
    initial_capex: float,
) -> StoreUnitEconomicsReport:
    """Deterministically calculate store-level P&L and unit economics."""
    if daily_cups <= 0 or operating_days <= 0:
        raise ValueError("daily_cups and operating_days must be positive.")
    if list_price_asp <= 0 or net_realized_asp <= 0:
        raise ValueError("ASP values must be positive.")

    monthly_cups = daily_cups * operating_days
    monthly_gross_gmv = monthly_cups * list_price_asp
    monthly_net_revenue = monthly_cups * net_realized_asp
    coupon_subsidy_rate = 1.0 - (net_realized_asp / list_price_asp)

    unit_variable_cost = unit_cogs_per_cup + unit_packaging_delivery_cost
    monthly_cogs = monthly_cups * unit_variable_cost
    monthly_gross_profit = monthly_net_revenue - monthly_cogs
    gross_margin_pct = (monthly_gross_profit / monthly_net_revenue) * 100.0

    monthly_fixed_costs = monthly_rent + monthly_labor + monthly_utilities_depreciation
    monthly_operating_profit = monthly_gross_profit - monthly_fixed_costs
    store_operating_margin_pct = (monthly_operating_profit / monthly_net_revenue) * 100.0

    unit_contribution_margin = net_realized_asp - unit_variable_cost
    if unit_contribution_margin <= 0:
        daily_breakeven_cups = math.inf
    else:
        daily_breakeven_cups = (monthly_fixed_costs / unit_contribution_margin) / operating_days

    capex_payback_months: float | None
    if monthly_operating_profit > 0:
        capex_payback_months = round(initial_capex / monthly_operating_profit, 2)
    else:
        capex_payback_months = None

    return StoreUnitEconomicsReport(
        operating_days=operating_days,
        daily_cups=round(daily_cups, 2),
        monthly_cups=round(monthly_cups, 2),
        list_price_asp=round(list_price_asp, 2),
        net_realized_asp=round(net_realized_asp, 2),
        coupon_subsidy_rate=round(coupon_subsidy_rate * 100.0, 2),
        monthly_gross_gmv=round(monthly_gross_gmv, 2),
        monthly_net_revenue=round(monthly_net_revenue, 2),
        monthly_cogs=round(monthly_cogs, 2),
        monthly_gross_profit=round(monthly_gross_profit, 2),
        gross_margin_pct=round(gross_margin_pct, 2),
        monthly_fixed_costs=round(monthly_fixed_costs, 2),
        monthly_operating_profit=round(monthly_operating_profit, 2),
        store_operating_margin_pct=round(store_operating_margin_pct, 2),
        daily_breakeven_cups=round(daily_breakeven_cups, 2),
        capex_payback_months=capex_payback_months,
    )


def compute_sssg_decomposition(
    df_stores: pd.DataFrame,
    *,
    min_tenure_months: int = 12,
) -> dict[str, float | int]:
    """Compute Same-Store Sales Growth (SSSG) with Volume vs ASP attribution.

    Expected DataFrame columns:
        store_id, tenure_months, cups_prev, net_rev_prev, cups_curr, net_rev_curr
    """
    required_cols = {
        "store_id",
        "tenure_months",
        "cups_prev",
        "net_rev_prev",
        "cups_curr",
        "net_rev_curr",
    }
    missing = required_cols - set(df_stores.columns)
    if missing:
        raise ValueError(f"Missing required columns for SSSG: {sorted(missing)}")

    mature = df_stores[df_stores["tenure_months"] >= min_tenure_months].copy()
    new_stores = df_stores[df_stores["tenure_months"] < min_tenure_months].copy()

    if mature.empty:
        raise ValueError("No mature stores satisfy the min_tenure_months threshold.")

    rev_prev = float(mature["net_rev_prev"].sum())
    rev_curr = float(mature["net_rev_curr"].sum())
    cups_prev = float(mature["cups_prev"].sum())
    cups_curr = float(mature["cups_curr"].sum())

    asp_prev = rev_prev / cups_prev
    asp_curr = rev_curr / cups_curr

    sssg_pct = ((rev_curr - rev_prev) / rev_prev) * 100.0
    volume_growth_pct = ((cups_curr - cups_prev) / cups_prev) * 100.0
    asp_growth_pct = ((asp_curr - asp_prev) / asp_prev) * 100.0

    sssg_r = round(sssg_pct, 2)
    vol_r = round(volume_growth_pct, 2)
    asp_r = round(asp_growth_pct, 2)
    interaction_r = round(sssg_r - vol_r - asp_r, 2)

    return {
        "mature_store_count": len(mature),
        "new_store_count": len(new_stores),
        "mature_rev_prev": round(rev_prev, 2),
        "mature_rev_curr": round(rev_curr, 2),
        "new_store_rev_curr": round(float(new_stores["net_rev_curr"].sum()), 2),
        "sssg_pct": sssg_r,
        "volume_contribution_pct": vol_r,
        "asp_contribution_pct": asp_r,
        "interaction_pct": interaction_r,
    }


# ============================================================================
# MODULE: src/ba_agent/domain/multi_industry.py
# ============================================================================

"""Expanded Five-Industry Business Analysis Operators & Synthetic Benchmark Generators.

Covers:
1. Chain Retail, F&B & FMCG (re-exported from chain_retail.py + multi-store synthetic dataset)
2. E-Commerce & Omnichannel Growth (Funnel, Return-Adjusted Net ROAS, Channel Contribution)
3. SaaS, TMT & Subscription Economy (ARR Waterfall, NDR/GDR, Rule of 40, Magic Number)
4. Manufacturing, Supply Chain & B2B (CVP Break-Even, Safety Margin, DIO/DSO/DPO/CCC)
5. Corporate Finance & Strategic Investment (DCF, Gordon Terminal Value, NPV Valuation)
"""



@dataclass(frozen=True)
class SaaSMetricsReport:
    """SaaS ARR waterfall, retention, and capital efficiency metrics."""

    starting_arr: float
    ending_arr: float
    net_new_arr: float
    ndr_pct: float
    gdr_pct: float
    rule_of_40_score: float
    magic_number: float


@dataclass(frozen=True)
class ManufacturingCVPReport:
    """Manufacturing Cost-Volume-Profit (CVP) and Cash Conversion Cycle (CCC) report."""

    unit_contribution_margin: float
    contribution_margin_ratio_pct: float
    breakeven_units: float
    breakeven_revenue: float
    margin_of_safety_pct: float
    operating_profit: float
    dio_days: float
    dso_days: float
    dpo_days: float
    cash_conversion_cycle_days: float


@dataclass(frozen=True)
class DCFValuationReport:
    """Discounted Cash Flow (DCF) enterprise valuation and NPV summary."""

    pv_explicit_fcfs: float
    terminal_value_undiscounted: float
    pv_terminal_value: float
    enterprise_value: float
    npv: float
    terminal_value_share_pct: float


def compute_ecommerce_channel_metrics(df_channels: pd.DataFrame) -> pd.DataFrame:
    """Compute e-commerce conversion funnel, return-adjusted Net GMV, and Net ROAS."""
    required = {
        "channel",
        "impressions",
        "clicks",
        "orders",
        "gross_gmv",
        "return_rate",
        "cogs_ratio",
        "ad_spend",
    }
    missing = required - set(df_channels.columns)
    if missing:
        raise ValueError(f"Missing e-commerce columns: {sorted(missing)}")

    out = df_channels.copy()
    out["ctr_pct"] = (out["clicks"] / out["impressions"] * 100.0).round(2)
    out["cvr_pct"] = (out["orders"] / out["clicks"] * 100.0).round(2)
    out["net_revenue"] = (out["gross_gmv"] * (1.0 - out["return_rate"])).round(2)
    out["gross_roas"] = (out["gross_gmv"] / out["ad_spend"]).round(2)
    out["net_realized_roas"] = (out["net_revenue"] / out["ad_spend"]).round(2)
    out["cpa_per_order"] = (out["ad_spend"] / out["orders"]).round(2)
    out["net_contribution_profit"] = (
        out["net_revenue"] * (1.0 - out["cogs_ratio"]) - out["ad_spend"]
    ).round(2)
    return out


def compute_saas_arr_metrics(
    *,
    starting_arr: float,
    new_arr: float,
    expansion_arr: float,
    contraction_arr: float,
    churned_arr: float,
    prior_quarter_sm_spend: float,
    yoy_revenue_growth_pct: float,
    fcf_margin_pct: float,
) -> SaaSMetricsReport:
    """Compute SaaS ARR waterfall, NDR, GDR, Rule of 40, and SaaS Magic Number."""
    if starting_arr <= 0 or prior_quarter_sm_spend <= 0:
        raise ValueError("starting_arr and prior_quarter_sm_spend must be positive.")

    net_new_arr = new_arr + expansion_arr - contraction_arr - churned_arr
    ending_arr = starting_arr + net_new_arr
    ndr_pct = ((starting_arr + expansion_arr - contraction_arr - churned_arr) / starting_arr) * 100.0
    gdr_pct = ((starting_arr - contraction_arr - churned_arr) / starting_arr) * 100.0
    rule_of_40 = yoy_revenue_growth_pct + fcf_margin_pct
    magic_number = net_new_arr / prior_quarter_sm_spend

    return SaaSMetricsReport(
        starting_arr=round(starting_arr, 2),
        ending_arr=round(ending_arr, 2),
        net_new_arr=round(net_new_arr, 2),
        ndr_pct=round(ndr_pct, 2),
        gdr_pct=round(gdr_pct, 2),
        rule_of_40_score=round(rule_of_40, 2),
        magic_number=round(magic_number, 2),
    )


def compute_manufacturing_cvp_and_ccc(
    *,
    units_sold: float,
    unit_price: float,
    unit_variable_cost: float,
    fixed_overhead: float,
    avg_inventory: float,
    avg_accounts_receivable: float,
    avg_accounts_payable: float,
) -> ManufacturingCVPReport:
    """Compute manufacturing CVP break-even, safety margin, and working capital CCC."""
    unit_cm = unit_price - unit_variable_cost
    if unit_cm <= 0:
        raise ValueError("unit_price must exceed unit_variable_cost for positive contribution.")

    revenue = units_sold * unit_price
    total_variable_cost = units_sold * unit_variable_cost
    cm_ratio = (unit_cm / unit_price) * 100.0
    breakeven_units = fixed_overhead / unit_cm
    breakeven_revenue = breakeven_units * unit_price
    margin_of_safety_pct = ((units_sold - breakeven_units) / units_sold) * 100.0
    operating_profit = (units_sold * unit_cm) - fixed_overhead

    annual_cogs = total_variable_cost + (fixed_overhead * 0.6)
    dio_r = round((avg_inventory / annual_cogs) * 365.0, 2)
    dso_r = round((avg_accounts_receivable / revenue) * 365.0, 2)
    dpo_r = round((avg_accounts_payable / annual_cogs) * 365.0, 2)
    ccc_r = round(dio_r + dso_r - dpo_r, 2)

    return ManufacturingCVPReport(
        unit_contribution_margin=round(unit_cm, 2),
        contribution_margin_ratio_pct=round(cm_ratio, 2),
        breakeven_units=round(breakeven_units, 2),
        breakeven_revenue=round(breakeven_revenue, 2),
        margin_of_safety_pct=round(margin_of_safety_pct, 2),
        operating_profit=round(operating_profit, 2),
        dio_days=dio_r,
        dso_days=dso_r,
        dpo_days=dpo_r,
        cash_conversion_cycle_days=ccc_r,
    )


def compute_dcf_valuation(
    *,
    initial_investment: float,
    projected_fcfs: list[float],
    wacc: float,
    terminal_growth_rate: float,
) -> DCFValuationReport:
    """Compute DCF enterprise value, Gordon Growth terminal value, and NPV."""
    if not projected_fcfs:
        raise ValueError("projected_fcfs cannot be empty.")
    if wacc <= terminal_growth_rate:
        raise ValueError("wacc must be strictly greater than terminal_growth_rate.")

    pv_fcfs = sum(fcf / ((1.0 + wacc) ** idx) for idx, fcf in enumerate(projected_fcfs, start=1))
    n = len(projected_fcfs)
    terminal_val = (projected_fcfs[-1] * (1.0 + terminal_growth_rate)) / (wacc - terminal_growth_rate)
    pv_terminal = terminal_val / ((1.0 + wacc) ** n)
    ev = pv_fcfs + pv_terminal
    npv = ev - initial_investment
    tv_share = (pv_terminal / ev) * 100.0 if ev > 0 else 0.0

    return DCFValuationReport(
        pv_explicit_fcfs=round(pv_fcfs, 2),
        terminal_value_undiscounted=round(terminal_val, 2),
        pv_terminal_value=round(pv_terminal, 2),
        enterprise_value=round(ev, 2),
        npv=round(npv, 2),
        terminal_value_share_pct=round(tv_share, 2),
    )


def generate_all_synthetic_benchmarks(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Deterministically generate zero-PII multi-industry test datasets with provenance records."""
    rng = np.random.default_rng(seed)

    # 1. Chain Retail & F&B Stores (60 stores)
    store_ids = [f"STR-{i:04d}" for i in range(1, 61)]
    tenures = rng.integers(3, 36, size=60)
    cups_prev = np.where(tenures >= 12, rng.integers(9000, 18000, size=60), 0)
    cups_curr = np.where(
        tenures >= 12,
        (cups_prev * rng.uniform(0.95, 1.22, size=60)).astype(int),
        rng.integers(7500, 14000, size=60),
    )
    df_retail = pd.DataFrame(
        {
            "store_id": store_ids,
            "city_tier": rng.choice(["Tier1", "NewTier1", "Tier2", "Tier3"], size=60),
            "tenure_months": tenures,
            "cups_prev": cups_prev,
            "net_rev_prev": (cups_prev * rng.uniform(12.0, 14.5, size=60)).round(2),
            "cups_curr": cups_curr,
            "net_rev_curr": (cups_curr * rng.uniform(10.8, 13.5, size=60)).round(2),
        }
    )

    # 2. E-Commerce Omnichannel Ad Spend & Return Rates (6 channels)
    df_ecom = pd.DataFrame(
        [
            {"channel": "ShortVideo_Live", "impressions": 4200000, "clicks": 168000, "orders": 8400, "gross_gmv": 1680000.0, "return_rate": 0.38, "cogs_ratio": 0.45, "ad_spend": 360000.0},
            {"channel": "Search_SEM", "impressions": 1500000, "clicks": 90000, "orders": 5400, "gross_gmv": 972000.0, "return_rate": 0.12, "cogs_ratio": 0.45, "ad_spend": 180000.0},
            {"channel": "Social_KOL", "impressions": 2800000, "clicks": 112000, "orders": 4480, "gross_gmv": 896000.0, "return_rate": 0.25, "cogs_ratio": 0.45, "ad_spend": 210000.0},
            {"channel": "PrivateDomain_MiniApp", "impressions": 650000, "clicks": 97500, "orders": 9750, "gross_gmv": 1365000.0, "return_rate": 0.06, "cogs_ratio": 0.45, "ad_spend": 45000.0},
            {"channel": "Display_Feed", "impressions": 5000000, "clicks": 100000, "orders": 2500, "gross_gmv": 450000.0, "return_rate": 0.30, "cogs_ratio": 0.45, "ad_spend": 195000.0},
            {"channel": "Affiliate_CPS", "impressions": 1900000, "clicks": 76000, "orders": 3800, "gross_gmv": 608000.0, "return_rate": 0.18, "cogs_ratio": 0.45, "ad_spend": 91200.0},
        ]
    )

    # 3. SaaS Enterprise Subscription Accounts (80 anonymized enterprise accounts)
    acct_ids = [f"ENT-HASH-{i:04d}" for i in range(1, 81)]
    start_mrr = rng.uniform(2000.0, 25000.0, size=80).round(2)
    expansion = (start_mrr * rng.choice([0.0, 0.15, 0.30], p=[0.6, 0.25, 0.15], size=80)).round(2)
    churn = np.where(rng.random(size=80) < 0.07, start_mrr, 0.0).round(2)
    df_saas = pd.DataFrame(
        {
            "account_code": acct_ids,
            "plan_tier": rng.choice(["Pro", "Enterprise", "Strategic"], size=80),
            "starting_mrr": start_mrr,
            "expansion_mrr": np.where(churn > 0, 0.0, expansion),
            "churned_mrr": churn,
        }
    )

    datasets = {
        "SYNTH_RETAIL_STORES_V1": df_retail,
        "SYNTH_ECOM_CHANNELS_V1": df_ecom,
        "SYNTH_SAAS_ACCOUNTS_V1": df_saas,
    }

    provenance = [
        build_provenance_record(
            df_retail,
            dataset_id="SYNTH_RETAIL_STORES_V1",
            industry_domain="连锁新零售与现制饮品 (Chain Retail & F&B)",
            source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
            source_description="基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据）",
            time_span="2025-Q3 vs 2026-Q3 (12-Month YoY Window)",
            acquisition_method="ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)",
        ),
        build_provenance_record(
            df_ecom,
            dataset_id="SYNTH_ECOM_CHANNELS_V1",
            industry_domain="平台电商与全渠道增长 (E-Commerce & Omnichannel Growth)",
            source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
            source_description="涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细）",
            time_span="2026-11 Single Month Campaign Summary",
            acquisition_method="ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)",
        ),
        build_provenance_record(
            df_saas,
            dataset_id="SYNTH_SAAS_ACCOUNTS_V1",
            industry_domain="互联网与 SaaS 订阅经济 (SaaS & Subscription)",
            source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
            source_description="80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息）",
            time_span="2026-Q3 Subscription Cohort",
            acquisition_method="ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)",
        ),
    ]
    return datasets, provenance


# ============================================================================
# MODULE: src/ba_agent/llm/gemini_client.py
# ============================================================================

"""Official Google Gemini Interactions API client wrapper (google-genai >= 3.5.0)."""



@dataclass(frozen=True)
class GeminiTurnResult:
    """Normalized response from a Gemini Interactions API call."""

    interaction_id: str
    model: str
    output_text: str
    total_tokens: int | None = None


class GeminiInteractionsClient:
    """Wrapper around google-genai Interactions API adhering to Gemini 4 best practices.

    Note:
        Per Gemini 4 API specifications, custom sampling parameters (`temperature`,
        `top_p`, `top_k`) are omitted because Gemini 4 manages reasoning sampling natively.
    """

    def __init__(self, settings: AgentSettings | None = None) -> None:
        self.settings = settings or AgentSettings()
        client_kwargs: dict[str, Any] = {}
        if self.settings.gemini_api_key:
            client_kwargs["api_key"] = self.settings.gemini_api_key
        self._client = genai.Client(**client_kwargs)

    def interact(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        model: str | None = None,
        previous_interaction_id: str | None = None,
        max_output_tokens: int | None = None,
        tools: list[Any] | None = None,
    ) -> GeminiTurnResult:
        target_model = model or self.settings.gemini_coder_model
        kwargs: dict[str, Any] = {
            "model": target_model,
            "input": prompt,
        }
        if system_instruction:
            kwargs["system_instruction"] = system_instruction
        if previous_interaction_id:
            kwargs["previous_interaction_id"] = previous_interaction_id
        if max_output_tokens is not None:
            kwargs["generation_config"] = {"max_output_tokens": max_output_tokens}
        if tools:
            kwargs["tools"] = tools

        interaction = self._client.interactions.create(**kwargs)
        total_tokens = getattr(getattr(interaction, "usage", None), "total_tokens", None)
        return GeminiTurnResult(
            interaction_id=str(interaction.id),
            model=target_model,
            output_text=interaction.output_text or "",
            total_tokens=total_tokens,
        )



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
