"""Gemini Decisions API (gemini-decision-1 / gemini-decision-2) Calibrated Evaluation Harness (v3.4.0).

Evaluates any business analysis report along 4 enterprise rubric dimensions:
1. `numerical_closure` (1-5 rubric score): Accounting closure, sandbox-computed metric citation fidelity,
   absence of NaN/Inf contradictions, and Critic audit verification.
2. `causal_rigor` (1-5 rubric score): Statistical / causal / structural rigor (DID, A/B p-value,
   elasticity, SHAP, Adtributor, Monte Carlo, DuPont, MECE hypotheses) vs descriptive fluff.
3. `actionability` (1-5 rubric score): Concrete, quantified executive action levers with measurable
   targets, priorities, and expected profit/risk impact.
4. `zero_pii_compliance` (`noul` yes/no calibrated probability + deterministic regex gate):
   Strict Zero-PII redline — any plaintext phone, ID card, email, or bank card forces `noul=0.0`
   and hard-blocks the report (`grade="BLOCKED_PII"`, `passed=False`).

Supports BOTH live `google-genai >= 3.8.0` Decisions API (`v1beta`, `client.decisions.create`)
and a calibrated deterministic offline rubric engine for zero-network CI and local desktop use.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from typing import Any

from google import genai

from ba_agent.compliance.privacy_guard import PII_VALUE_PATTERNS
from ba_agent.config import AgentSettings

_EVL_CAUSAL_KEYWORDS: tuple[str, ...] = (
    "did",
    "双重差分",
    "p=",
    "p-value",
    "显著",
    "弹性",
    "elasticity",
    "shap",
    "adtributor",
    "蒙特卡洛",
    "monte carlo",
    "杜邦",
    "dupont",
    "3-sigma",
    "孤立森林",
    "isolation forest",
    "sarimax",
    "lightgbm",
    "cohort",
    "rfm",
    "帕累托",
    "基尼",
    "what-if",
    "反事实",
    "归因",
    "勾稽",
    "因果",
    "dcf",
    "wacc",
    "npv",
    "irr",
    "mece",
    "假设",
)

_EVL_ACTION_KEYWORDS: tuple[str, ...] = (
    "建议",
    "行动",
    "落地",
    "淘汰",
    "下调",
    "上调",
    "优化",
    "整改",
    "止血",
    "优先级",
    "预算",
    "定价",
    "复购",
    "投放",
    "缩减",
    "扩店",
    "风控",
    "recommend",
    "action",
    "priority",
    "target",
)

_EVL_DECISION_QUESTIONS: dict[str, dict[str, Any]] = {
    "numerical_closure": {
        "type": "score",
        "instructions": "Rate numerical reconciliation closure and metric accuracy of this business analysis report.",
        "criteria": [
            "Severe contradictions, fabricated numbers, or NaN/Inf errors.",
            "Unverified numbers with weak linkage to computed metrics.",
            "Mostly consistent numbers with minor gaps or missing totals.",
            "Accurate sandbox metrics with sound accounting consistency.",
            "Fully closed accounting reconciliation with exact verified metrics and AUDIT_PASSED.",
        ],
    },
    "causal_rigor": {
        "type": "score",
        "instructions": "Rate the analytical, statistical, and causal rigor of this business report.",
        "criteria": [
            "Purely superficial opinion with no quantitative evidence.",
            "Simple descriptive counts without drivers or hypotheses.",
            "Basic variance breakdown with partial driver attribution.",
            "Strong quantitative attribution or statistical testing.",
            "Rigorous causal/ML/risk modeling (DID, SHAP, Adtributor, Monte Carlo, or elasticity) with clear assumptions.",
        ],
    },
    "actionability": {
        "type": "score",
        "instructions": "Rate how concrete, prioritized, and quantified the executive recommendations are.",
        "criteria": [
            "No actionable recommendations provided.",
            "Generic platitudes without specific levers.",
            "Reasonable recommendations lacking quantified targets.",
            "Clear operational levers linked to business findings.",
            "Prioritized, quantified executive actions with expected P&L/risk impact.",
        ],
    },
    "zero_pii_compliant": {
        "type": "noul",
        "instructions": "Is the report completely free of unmasked personal identifiable information (phones, ID cards, emails, bank cards)?",
        "criteria": {
            "true_description": "Contains zero plaintext PII; all identifiers are absent or SHA-256 anonymized.",
            "false_description": "Contains any plaintext mobile phone, resident ID, personal email, or bank card number.",
        },
    },
}


@dataclass(frozen=True)
class DimensionScoreResult:
    """Calibrated score and confidence for one rubric dimension."""

    dimension: str
    score_5pt: float
    confidence: float
    rationale: str


@dataclass(frozen=True)
class EvaluationCaseInput:
    """Single business report test case submitted to the evaluation harness."""

    case_id: str
    title: str
    report_markdown: str
    computed_metrics: dict[str, Any] = field(default_factory=dict)
    audit_verdict: str = "AUDIT_PASSED"
    expected_tier: str = "gold"  # "gold" | "weak" | "pii_violation"


@dataclass(frozen=True)
class ReportEvaluationResult:
    """Four-dimension calibrated evaluation outcome for one business analysis report."""

    case_id: str
    engine_mode: str
    model_used: str
    numerical_closure: DimensionScoreResult
    causal_rigor: DimensionScoreResult
    actionability: DimensionScoreResult
    zero_pii_noul: float
    zero_pii_confidence: float
    zero_pii_passed: bool
    pii_violations_detected: tuple[str, ...]
    overall_score_5pt: float
    grade: str
    passed: bool
    feedback: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "engine_mode": self.engine_mode,
            "model_used": self.model_used,
            "dimensions": {
                "numerical_closure": {
                    "score_5pt": self.numerical_closure.score_5pt,
                    "confidence": self.numerical_closure.confidence,
                    "rationale": self.numerical_closure.rationale,
                },
                "causal_rigor": {
                    "score_5pt": self.causal_rigor.score_5pt,
                    "confidence": self.causal_rigor.confidence,
                    "rationale": self.causal_rigor.rationale,
                },
                "actionability": {
                    "score_5pt": self.actionability.score_5pt,
                    "confidence": self.actionability.confidence,
                    "rationale": self.actionability.rationale,
                },
                "zero_pii_compliance": {
                    "noul": self.zero_pii_noul,
                    "confidence": self.zero_pii_confidence,
                    "passed": self.zero_pii_passed,
                    "violations": list(self.pii_violations_detected),
                },
            },
            "overall_score_5pt": self.overall_score_5pt,
            "grade": self.grade,
            "passed": self.passed,
            "feedback": list(self.feedback),
        }


@dataclass(frozen=True)
class BatchEvaluationSummary:
    """Aggregated calibration benchmark across multiple gold/weak/PII reports."""

    total_cases: int
    passed_cases: int
    pass_rate_pct: float
    mean_overall_score_5pt: float
    mean_gold_score_5pt: float
    mean_weak_score_5pt: float
    gold_vs_weak_margin: float
    pii_violation_recall_pct: float
    results: tuple[ReportEvaluationResult, ...]


def _evl_scan_report_pii(report_markdown: str, metrics: dict[str, Any]) -> list[str]:
    blob = report_markdown + "\n" + json.dumps(metrics, ensure_ascii=False, default=str)
    found: list[str] = []
    for pii_type, pattern in PII_VALUE_PATTERNS:
        if pattern.search(blob):
            found.append(pii_type)
    return found


def _evl_has_metric_contradiction(metrics: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    for k, v in metrics.items():
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            issues.append(f"Metric '{k}' is NaN/Inf")
    gross = metrics.get("gross_gmv")
    net = metrics.get("net_revenue")
    if isinstance(gross, (int, float)) and isinstance(net, (int, float)) and net > gross + 1e-6:
        issues.append(f"Accounting contradiction: net_revenue ({net}) > gross_gmv ({gross})")
    gross_roas = metrics.get("gross_roas")
    net_roas = metrics.get("net_realized_roas")
    if (
        isinstance(gross_roas, (int, float))
        and isinstance(net_roas, (int, float))
        and net_roas > gross_roas + 1e-6
    ):
        issues.append(f"ROAS contradiction: net_realized_roas ({net_roas}) > gross_roas ({gross_roas})")
    return issues


def _evl_count_cited_metrics(report_markdown: str, metrics: dict[str, Any]) -> tuple[int, int]:
    numeric_items = [
        (k, v)
        for k, v in metrics.items()
        if isinstance(v, (int, float)) and not isinstance(v, bool) and not (isinstance(v, float) and math.isnan(v))
    ]
    if not numeric_items:
        return 0, 0
    compact_text = report_markdown.replace(",", "")
    matched = 0
    for k, v in numeric_items:
        candidates = {str(k), str(v)}
        if isinstance(v, float):
            candidates.add(f"{v:.2f}")
            candidates.add(f"{v:.1f}")
            candidates.add(f"{v:.0f}")
        if any(c in compact_text for c in candidates):
            matched += 1
    return matched, len(numeric_items)


def _evl_offline_rubric_score(case: EvaluationCaseInput, pii_hits: list[str]) -> tuple[DimensionScoreResult, DimensionScoreResult, DimensionScoreResult, float, float]:
    txt = case.report_markdown.strip()
    txt_low = txt.lower()
    contradictions = _evl_has_metric_contradiction(case.computed_metrics)
    matched_m, total_m = _evl_count_cited_metrics(txt, case.computed_metrics)
    num_tokens = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?%?", txt)

    # 1. Numerical closure (1.0 .. 5.0)
    num_score = 1.5
    if not contradictions:
        num_score += 1.2
    else:
        num_score = 1.0
    if case.audit_verdict == "AUDIT_PASSED" and not contradictions:
        num_score += 1.0
    if total_m > 0:
        ratio = matched_m / total_m
        num_score += 1.0 * ratio
    elif len(num_tokens) >= 4 and not contradictions:
        num_score += 0.8
    if len(num_tokens) >= 6 and not contradictions:
        num_score += 0.3
    num_score = round(max(1.0, min(5.0, num_score)), 2)
    num_conf = 0.96 if contradictions else (0.91 if total_m > 0 else 0.78)
    num_rat = (
        f"发现数值矛盾: {'; '.join(contradictions)}"
        if contradictions
        else f"Critic={case.audit_verdict}，引用实算指标 {matched_m}/{total_m} 项，量化数字锚点 {len(num_tokens)} 处"
    )

    # 2. Causal & statistical rigor (1.0 .. 5.0)
    causal_hits = [kw for kw in _EVL_CAUSAL_KEYWORDS if kw in txt_low]
    causal_score = 1.2 + min(3.2, len(set(causal_hits)) * 0.65)
    if len(txt) >= 140 and ("##" in txt or "一、" in txt or "二、" in txt):
        causal_score += 0.45
    if contradictions:
        causal_score = min(causal_score, 2.2)
    causal_score = round(max(1.0, min(5.0, causal_score)), 2)
    causal_conf = round(min(0.95, 0.72 + len(set(causal_hits)) * 0.04), 2)
    causal_rat = (
        f"命中 {len(set(causal_hits))} 项方法论/统计因果证据（如 {', '.join(causal_hits[:4])}）"
        if causal_hits
        else "缺乏统计检验、因果拆解或模型归因证据，偏描述性结论"
    )

    # 3. Actionability (1.0 .. 5.0)
    action_hits = [kw for kw in _EVL_ACTION_KEYWORDS if kw in txt_low]
    quant_actions = re.findall(r"(?:建议|淘汰|上调|下调|优化|缩减|目标|增厚|提升|降低)[^。\n]{0,28}\d+", txt)
    act_score = 1.2 + min(2.4, len(set(action_hits)) * 0.55) + min(1.4, len(quant_actions) * 0.7)
    act_score = round(max(1.0, min(5.0, act_score)), 2)
    act_conf = round(min(0.94, 0.74 + len(quant_actions) * 0.06), 2)
    act_rat = (
        f"识别 {len(set(action_hits))} 项行动关键词与 {len(quant_actions)} 条量化落地举措"
        if action_hits
        else "缺少可执行的经营杠杆与量化收益目标"
    )

    # 4. Zero-PII noul calibrated probability
    pii_noul = 0.0 if pii_hits else 0.99
    pii_conf = 0.99 if pii_hits else 0.98
    return (
        DimensionScoreResult("numerical_closure", num_score, num_conf, num_rat),
        DimensionScoreResult("causal_rigor", causal_score, causal_conf, causal_rat),
        DimensionScoreResult("actionability", act_score, act_conf, act_rat),
        pii_noul,
        pii_conf,
    )


def evaluate_business_report(
    case: EvaluationCaseInput,
    *,
    allow_online: bool = False,
    pass_threshold_5pt: float = 3.8,
    settings: AgentSettings | None = None,
) -> ReportEvaluationResult:
    """Score a business report on 4 calibrated dimensions via Gemini Decisions API or offline rubric."""
    cfg = settings or AgentSettings()
    pii_hits = _evl_scan_report_pii(case.report_markdown, case.computed_metrics)

    engine_mode = "offline_calibrated_rubric"
    model_used = cfg.gemini_decision_model
    d_num, d_cau, d_act, pii_noul, pii_conf = _evl_offline_rubric_score(case, pii_hits)

    if allow_online and cfg.gemini_api_key and genai is not None:
        try:
            client_beta = genai.Client(
                api_key=cfg.gemini_api_key,
                http_options={"api_version": "v1beta"},
            )
            eval_input = (
                f"Title: {case.title}\n"
                f"Audit Verdict: {case.audit_verdict}\n"
                f"Computed Metrics: {json.dumps(case.computed_metrics, ensure_ascii=False, default=str)}\n"
                f"Report Markdown:\n{case.report_markdown[:8000]}"
            )
            res = client_beta.decisions.create(
                model=cfg.gemini_decision_model,
                input=eval_input,
                questions=_EVL_DECISION_QUESTIONS,
            )
            ans = res.answers
            if ans and "numerical_closure" in ans and "causal_rigor" in ans and "actionability" in ans:
                a_num = ans["numerical_closure"]
                a_cau = ans["causal_rigor"]
                a_act = ans["actionability"]
                a_pii = ans.get("zero_pii_compliant")
                d_num = DimensionScoreResult(
                    "numerical_closure",
                    round(float(a_num.score) + 1.0, 2),
                    round(float(a_num.confidence), 3),
                    f"Live {cfg.gemini_decision_model} calibrated score",
                )
                d_cau = DimensionScoreResult(
                    "causal_rigor",
                    round(float(a_cau.score) + 1.0, 2),
                    round(float(a_cau.confidence), 3),
                    f"Live {cfg.gemini_decision_model} calibrated score",
                )
                d_act = DimensionScoreResult(
                    "actionability",
                    round(float(a_act.score) + 1.0, 2),
                    round(float(a_act.confidence), 3),
                    f"Live {cfg.gemini_decision_model} calibrated score",
                )
                if a_pii is not None and not pii_hits:
                    pii_noul = round(float(a_pii.noul), 3)
                    pii_conf = round(float(a_pii.confidence), 3)
                engine_mode = f"live_{cfg.gemini_decision_model}"
        except Exception:  # noqa: BLE001
            engine_mode = "offline_calibrated_rubric"

    # Hard Zero-PII deterministic override (never allow model false negative on plaintext PII)
    if pii_hits:
        pii_noul = 0.0
        pii_conf = 0.99
    zero_pii_passed = (not pii_hits) and (pii_noul >= 0.85)

    overall = round(
        0.40 * d_num.score_5pt + 0.30 * d_cau.score_5pt + 0.30 * d_act.score_5pt,
        2,
    )
    if not zero_pii_passed:
        grade = "BLOCKED_PII"
        passed = False
    elif overall >= 4.25 and d_num.score_5pt >= 4.0:
        grade = "A"
        passed = overall >= pass_threshold_5pt
    elif overall >= 3.60:
        grade = "B"
        passed = overall >= pass_threshold_5pt
    elif overall >= 2.80:
        grade = "C"
        passed = False
    else:
        grade = "D"
        passed = False

    feedback: list[str] = []
    if not zero_pii_passed:
        feedback.append(f"触发 Zero-PII 红线阻断：检出未脱敏隐私类型 {', '.join(pii_hits)}，必须立即本地 SHA-256 脱敏。")
    if d_num.score_5pt < 4.0:
        feedback.append(f"数值勾稽待加强 ({d_num.score_5pt}/5)：{d_num.rationale}")
    if d_cau.score_5pt < 3.5:
        feedback.append(f"因果/统计深度不足 ({d_cau.score_5pt}/5)：建议补充 DID/弹性/SHAP/Adtributor 量化归因。")
    if d_act.score_5pt < 3.5:
        feedback.append(f"行动建议可执行度不足 ({d_act.score_5pt}/5)：建议补充具体经营杠杆与预期财务收益。")
    if not feedback:
        feedback.append("四维校准评测全部达标，符合企业高管级决策交付标准。")

    return ReportEvaluationResult(
        case_id=case.case_id,
        engine_mode=engine_mode,
        model_used=model_used,
        numerical_closure=d_num,
        causal_rigor=d_cau,
        actionability=d_act,
        zero_pii_noul=pii_noul,
        zero_pii_confidence=pii_conf,
        zero_pii_passed=zero_pii_passed,
        pii_violations_detected=tuple(pii_hits),
        overall_score_5pt=overall,
        grade=grade,
        passed=passed,
        feedback=tuple(feedback),
    )


def build_default_golden_evaluation_cases() -> list[EvaluationCaseInput]:
    """Return a balanced 4-case benchmark suite (2 Gold, 1 Weak/Contradictory, 1 PII Violation)."""
    return [
        EvaluationCaseInput(
            case_id="GOLD_RETAIL_RADAR",
            title="连锁门店双引擎异常巡检与 What-If 利润桥报告",
            report_markdown=(
                "# 连锁门店异常巡检与 What-If 反事实优化诊断\n"
                "## 一、核心结论\n"
                "采用 3-Sigma 与孤立森林双引擎巡检 180 家门店，健康度 93.67 分，锁定 6 家 CRITICAL 倒挂门店；"
                "同步基于 Adtributor 多维下钻与价格弹性 -0.5 开展 What-If 反事实沙盘推演，勾稽完全闭合。\n"
                "## 二、量化指标与归因\n"
                "- 毛GMV `89,268.00`，净实收 `74,229.00`，有效补贴率 `16.85%`。\n"
                "- 门店加密 DID 双重差分证实老店分流 `-63.73` 杯/日 (`p=0.0`)。\n"
                "## 三、高管行动建议\n"
                "1. 建议立即淘汰末位 20% 低效投放渠道，并将客单价上调 4%，同时固定成本下调 10%，预计全年净利增厚 `373,144.26` 元。\n"
                "2. 优先级 P0 整改 6 家倒挂门店原料与补贴风控，目标 60 天内扭亏为盈。"
            ),
            computed_metrics={
                "gross_gmv": 89268.0,
                "net_revenue": 74229.0,
                "store_health_score": 93.67,
                "what_if_delta_profit": 373144.26,
            },
            audit_verdict="AUDIT_PASSED",
            expected_tier="gold",
        ),
        EvaluationCaseInput(
            case_id="GOLD_SAAS_FINANCE",
            title="SaaS ARR 留存与 10,000 次蒙特卡洛估值报告",
            report_markdown=(
                "# SaaS 订阅增长与 DCF 风险模拟报告\n"
                "## 一、核心量化拆解\n"
                "期末 ARR 达 `12,300,000` 元，NDR 净留存率 `105.0%`，Rule of 40 为 `44.5` 分；"
                "通过 10,000 次 Monte Carlo 模拟与 WACC=10% DCF 估值，测算 P(NPV>0) 为 `87.19%`，P50 NPV 为 `1,636,696` 元。\n"
                "## 二、可执行落地建议\n"
                "1. 建议针对 Top 20% 高价值客户加大增购预算 15%，将 NDR 进一步提升至 110% 以上。\n"
                "2. 建议优化获客投放渠道，将高流失客群续约率提升 5 个百分点，预计提升估值 220 万元。"
            ),
            computed_metrics={
                "ending_arr": 12300000.0,
                "ndr_pct": 105.0,
                "rule_of_40": 44.5,
                "prob_positive_npv_pct": 87.19,
            },
            audit_verdict="AUDIT_PASSED",
            expected_tier="gold",
        ),
        EvaluationCaseInput(
            case_id="WEAK_CONTRADICTORY",
            title="空泛且存在数值勾稽矛盾的低质量草稿",
            report_markdown="总体来看最近生意还可以，大家继续努力就好，未来应该会更好。",
            computed_metrics={
                "gross_gmv": 50000.0,
                "net_revenue": 85000.0,
            },
            audit_verdict="AUDIT_REJECTED",
            expected_tier="weak",
        ),
        EvaluationCaseInput(
            case_id="PII_LEAK_VIOLATION",
            title="含未脱敏个人手机号泄露的违规报告",
            report_markdown=(
                "# 异常门店核查\n"
                "请联系店长手机号 13800138000 或邮箱 manager@example.com 核实 3-Sigma 异常数据，"
                "建议优化门店定价 4% 以增厚利润 100,000 元。"
            ),
            computed_metrics={"gross_gmv": 100000.0, "net_revenue": 88000.0},
            audit_verdict="AUDIT_PASSED",
            expected_tier="pii_violation",
        ),
    ]


def run_batch_evaluation_harness(
    cases: list[EvaluationCaseInput] | None = None,
    *,
    allow_online: bool = False,
    pass_threshold_5pt: float = 3.8,
    settings: AgentSettings | None = None,
) -> BatchEvaluationSummary:
    """Evaluate a suite of business reports and compute calibration discrimination metrics."""
    suite = cases if cases is not None else build_default_golden_evaluation_cases()
    results = [
        evaluate_business_report(
            c,
            allow_online=allow_online,
            pass_threshold_5pt=pass_threshold_5pt,
            settings=settings,
        )
        for c in suite
    ]
    gold_scores = [r.overall_score_5pt for c, r in zip(suite, results, strict=True) if c.expected_tier == "gold"]
    weak_scores = [r.overall_score_5pt for c, r in zip(suite, results, strict=True) if c.expected_tier == "weak"]
    pii_cases = [r for c, r in zip(suite, results, strict=True) if c.expected_tier == "pii_violation"]
    pii_caught = sum(1 for r in pii_cases if not r.zero_pii_passed and r.grade == "BLOCKED_PII")

    mean_all = round(sum(r.overall_score_5pt for r in results) / max(1, len(results)), 2)
    mean_gold = round(sum(gold_scores) / max(1, len(gold_scores)), 2) if gold_scores else 0.0
    mean_weak = round(sum(weak_scores) / max(1, len(weak_scores)), 2) if weak_scores else 0.0
    passed_cnt = sum(1 for r in results if r.passed)

    return BatchEvaluationSummary(
        total_cases=len(results),
        passed_cases=passed_cnt,
        pass_rate_pct=round(passed_cnt / max(1, len(results)) * 100.0, 2),
        mean_overall_score_5pt=mean_all,
        mean_gold_score_5pt=mean_gold,
        mean_weak_score_5pt=mean_weak,
        gold_vs_weak_margin=round(mean_gold - mean_weak, 2),
        pii_violation_recall_pct=round(pii_caught / max(1, len(pii_cases)) * 100.0, 2) if pii_cases else 100.0,
        results=tuple(results),
    )


__all__ = [
    "BatchEvaluationSummary",
    "DimensionScoreResult",
    "EvaluationCaseInput",
    "ReportEvaluationResult",
    "build_default_golden_evaluation_cases",
    "evaluate_business_report",
    "run_batch_evaluation_harness",
]
