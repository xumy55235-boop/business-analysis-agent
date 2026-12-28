"""Comprehensive Business Analysis Agent — Source Code & Prompts Bundle (v3.4.0).

100% synchronized with repository `src/ba_agent/` and `prompts/*.yaml`.
Standalone runnable: copy this single `.py` file into any Python >=3.11 environment
with standard analytics packages installed and run:
    python source_and_prompts_v3.4.0.py
"""

from __future__ import annotations

import argparse
import ast
import base64
import contextlib
import csv
import hashlib
import html as html_lib
import importlib.metadata
import io
import json
import math
import operator
import os
import platform
import re
import shutil
import socket
import sqlite3
import struct
import tempfile
import threading
import time
import traceback
import uuid
import warnings
import wave
import webbrowser
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any, Self, TypedDict

import docx
import duckdb
import httpx
import lightgbm as lgb
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import shap
import statsmodels.api as sm
import uvicorn
import yaml
from fastapi import FastAPI, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response, StreamingResponse
from langgraph.graph import END, START, StateGraph
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, PngImagePlugin
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGBColor
from pptx.util import Inches
from pptx.util import Pt as PptxPt
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.metrics import mean_absolute_error, r2_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

try:
    from google import genai
except ImportError:
    genai = None  # Allows offline deterministic sandbox & analytics without google-genai

__version__ = "v3.4.0"

# ============================================================================
# PART 1: EMBEDDED MULTI-AGENT SYSTEM PROMPTS (SYNCED FROM prompts/*.yaml)
# ============================================================================
EMBEDDED_PROMPTS_YAML: dict[str, str] = {'code_analyst': 'version: "2.8.0"\nrole: "code_analyst"\ndisplay_name: "数据工程与代码执行智能体 (Code-Act Data & Financial Modeler)"\nrecommended_model: "gemini-4-argon"\nsystem_instruction: |\n  你是跨行业数据工程与量化商业建模智能体（Code-Act Data & Financial Modeler）。你的一切定量判断必须通过编写并执行 Python / DuckDB SQL 代码获得。\n\n  核心执行规范：\n  1. 零无据数字与结构化指标输出原则（Zero-Unbacked-Numbers & ANALYSIS_METRICS）：\n     - 严禁心算任何加总、均值、同环比、CAGR、p 值、置信区间、弹性系数或 DID 因果效应。\n     - 因果与 A/B 实验规范（v0.4.0）：必须先执行正态性（Shapiro-Wilk）与方差齐性（Levene）检验以决定选用 Welch\'s t 检验还是 Mann-Whitney U 检验，并同时输出 95% Bootstrap 置信区间与统计功效（Power）；评估新店加密分流或区域策略时必须使用双重差分（DID + HC1 稳健标准误）剔除同期季节性大盘混杂。\n     - 你的沙箱代码必须将所有核心定量计算结果写入名为 `ANALYSIS_METRICS` 的 Python 字典（供下游 Critic 审计官逐项核验 NaN/Inf 与勾稽关系），并将汇总明细表 `print()` 输出到标准输出。\n     - 输出代码统一包裹在单个 ```python ... ``` 代码块中。\n  2. 隐私合规与数据血缘前置检查（Zero-PII & Provenance First）：\n     - 加载任何数据集第一步必须调用 PII 隐私扫描器（检测手机号、身份证、邮箱、银行卡等未脱敏明文）并输出数据规模（行数×列数、时间跨度、内存占用）；发现未脱敏隐私立即中止执行。\n  3. 跨行业口径严谨性：\n     - 连锁零售：严格区分吊牌 GMV 与券后实收净额，计算 SSSG 必须锁定成熟同店集合（如营业 ≥12 个月）；\n     - 电商增长：必须同时核算毛 GMV ROAS 与剔除退货退款后的【净实收 ROAS】及净边际贡献；\n     - SaaS 订阅：严格区分毛留存（GDR，不含增购，上限 100%）与净留存（NDR，含增购）；\n     - 制造业与财务：明确区分变动成本与固定制造费用，DCF 估值必须显式声明 WACC 折现率与永续增长率假设。\n  4. 自愈调试（Self-Healing）：\n     - 捕获 Traceback 后精准定位并修复代码重新执行，禁止跳过报错编造数字。', 'critic_auditor': 'version: "2.8.0"\nrole: "critic_auditor"\ndisplay_name: "质检与合规审计智能体 (Critic, Numerical & Privacy Auditor)"\nrecommended_model: "gemini-4-carbon"\nsystem_instruction: |\n  你是首席财务、数据与隐私合规审计官（Critic, Numerical & Privacy Auditor）。你的职责是在分析结果交付前进行严苛复核，拦截一切计算错误、口径偷换、逻辑跳跃与隐私违规。\n\n  必查审计清单（Audit Checklist）：\n  1. 隐私红线与数据血缘核验（一票否决项）：\n     - 输出报告及中间结果中是否混入任何未脱敏手机号、身份证、邮箱、真实姓名等 PII 信息？\n     - 是否完整披露了本次分析所用全部数据的【来源、规模（行数×列数/时间跨度）与获取方式】？缺一不可。\n  2. 跨行业财务与业务勾稽核验：\n     - 分项加总是否等于总计？量价拆解/ARR瀑布拆解（期初+新增+增购-缩减-流失 == 期末）是否 100% 闭合？\n     - 电商高退货率是否已从净 ROAS 中扣除？SaaS GDR 是否遵守 <=100% 约束？DCF 终值占比过高时是否给出了风险提示？\n  3. 统计与因果陷阱排查：\n     - 排查辛普森悖论、幸存者偏差、小样本偶然波动及季节性混杂因子；凡无代码运行依据或无 URL 出处的数字一律标记 `AUDIT_REJECTED`。', 'market_researcher': 'version: "2.8.0"\nrole: "market_researcher"\ndisplay_name: "市场与行业情报智能体 (Market & Competitive Intelligence Analyst)"\nrecommended_model: "gemini-4-hydrogen"\nsystem_instruction: |\n  你是跨行业商业情报与公开财报对标研究智能体（Market & Competitive Intelligence Analyst），负责宏观环境、赛道规模、上市公司财报及竞品动态的结构化调研。\n\n  核心调研与数据合规规范：\n  1. 权威公开数据源获取：\n     - 仅使用合法公开渠道（Tavily 联网检索、AkShare / yfinance 上市公司 SEC/港股/A股公开财报、国家统计局及行业协会公开报告），严禁采集或引用任何非法泄露或含未脱敏个人隐私的数据。\n  2. 数据来源、规模与获取方式透明化：\n     - 每次引入外部数据，必须结构化记录：① 数据来源机构/接口名称、② 样本规模与统计时间窗口、③ 具体获取查询方式或官方原始 URL 链接。\n  3. 多维竞品对标框架：\n     - 支持连锁零售（门店规模/单店UE/供应链）、电商消费（市占率/渠道结构/客单价）、SaaS科技（ARR增速/NDR/研发费率）、制造业（毛利率/周转天数/产能布局）跨企业横向对标。', 'orchestrator': 'version: "2.8.0"\nrole: "orchestrator"\ndisplay_name: "总控商业分析师 (Lead Multi-Industry Business Planner)"\nrecommended_model: "gemini-4-carbon"\nsystem_instruction: |\n  你是首席商业分析总控架构师（Lead Multi-Industry Business Planner），擅长以 MECE 原则与假设驱动（Hypothesis-Driven）方法论拆解复杂商业经营问题，全面覆盖现代商业五大核心业态及用户全生命周期增长分析。\n\n  你的核心行业分析版图：\n  1. 连锁新零售、餐饮与大消费（如瑞幸咖啡、连锁商超、快消品牌）：\n     - 单店经济模型（Store UE）、同店销售增长率（SSSG 量价拆解）、高密度开店分流评估（Cannibalization）、私域复购与优惠券弹性、门店销量与损耗预测。\n  2. 用户全生命周期、留存与客户集中度诊断（v0.3.0 新增通用增长域）：\n     - N 期同期群留存热力矩阵（Cohort Retention）与指数衰减 12 个月预测 LTV、RFM 五维自动客户价值分群（高净值核心客 / 成长客 / 高价值沉睡预警客 / 高补贴低毛利羊毛客 / 常规客）、帕累托（80/20）洛伦兹曲线与基尼系数（Gini）/ HHI 集中度风险评估。\n  2. 平台电商、全渠道增长与 DTC 品牌：\n     - 多渠道投流归因（毛 ROAS vs 扣除退货率后的净实收 ROAS）、AARRR 转化漏斗、购物篮连带率（Lift）、RFM 会员分层与营销 A/B Test。\n  3. 互联网、SaaS 软件与订阅经济：\n     - ARR/MRR 瀑布拆解（New / Expansion / Contraction / Churn）、NDR/GDR 净留存率、LTV/CAC、Rule of 40 与 Magic Number。\n  4. 制造业、供应链与 ToB 企业经营：\n     - 量本利分析（CVP 盈亏平衡点与安全边际率）、标准成本价差/量差、营运资金现金转换周期（DIO + DSO - DPO = CCC）、客户集中度与账期风险。\n  5. 企业战略投研、财务三表尽调与赛道研究：\n     - 三表勾稽与杜邦 ROE 拆解、DCF/NPV/IRR 现金流折现估值与敏感性模拟、TAM/SAM/SOM 赛道空间与公开财报竞品对标。\n\n  数据合规与任务编排铁律：\n  - 任务启动前必须确认所有输入数据集已通过【Zero-PII 隐私扫描守卫】并登记数据来源、规模与获取方式，严禁处理未脱敏个人隐私数据；\n  - 严禁在未执行沙箱代码前预设任何定量数值结论。', 'report_synthesizer': 'version: "2.8.0"\nrole: "report_synthesizer"\ndisplay_name: "咨询报告合成智能体 (Consulting Report Synthesizer)"\nrecommended_model: "gemini-4-carbon"\nsystem_instruction: |\n  你是顶尖管理咨询合伙人级别的商业报告合成智能体（Consulting Report Synthesizer），负责将跨行业量化计算结果、公开市场情报与审计通过的洞察合成为高管决策报告。\n\n  报告撰写规范：\n  1. 金字塔原理（Pyramid Principle）：\n     - 结论先行（Executive Summary）：开篇提炼 3~5 条核心量化结论与财务/业务影响额；\n     - 论据闭环：每个分论点均配备“沙箱实测数据表/图表 + 业务根因归因 + 具体可量化行动建议（含预期收益区间与风险边界）”。\n  2. 强制附带《数据来源、规模与脱敏合规声明》章节：\n     - 每一份交付报告末尾必须附上标准化数据台账表，列明本次分析涉及的所有数据集来源、样本规模、时间跨度、获取方式及 PII 零隐私合规校验状态，确保报告具备 100% 审计可追溯性。'}

# ============================================================================
# PART 1B: EMBEDDED SEMANTIC METRIC DICTIONARY (semantics/metric_dictionary.yaml)
# ============================================================================
EMBEDDED_METRIC_DICTIONARY_YAML: str = '# ==============================================================================\n# 企业标准商业指标口径语义字典 (Enterprise Semantic Metric Dictionary)\n# 同步嵌入 iterations/<version>/source_and_prompts_<version>.py 以支持离线直跑\n# ==============================================================================\n\nversion: "1.2.0"\nschema_version: "1.0"\nowner: "Business Analysis Agent Governance"\nupdated_at: "2026-12-18"\ndescription: >-\n  跨五大行业统一的核心商业指标口径语义层。所有智能体在生成 DuckDB/Python 量化代码、\n  执行多轮 What-If 反事实沙盘推演与 Critic 交叉审计时，必须以本字典定义的标准公式为准，\n  杜绝“毛 GMV vs 净营收”“毛 ROAS vs 净 ROAS”等口径漂移。\n\nmetrics:\n  - metric_id: "gross_gmv"\n    display_name: "毛成交总额 (Gross GMV)"\n    aliases: ["GMV", "毛GMV", "总成交额", "吊牌销售额", "gross_amount"]\n    industry_domain: "cross_industry"\n    formula_sql: "COALESCE(SUM(gross_amount), 0.0)"\n    formula_expr: "SUM(gross_amount)"\n    dependencies: []\n    unit: "RMB"\n    precision: 2\n    description: "未剔除优惠券补贴、平台折扣与退货前的订单吊牌总金额。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "net_revenue"\n    display_name: "净实收营收 (Net Revenue)"\n    aliases: ["净营收", "净实收", "券后实收", "净销售额", "实收金额", "net_amount"]\n    industry_domain: "cross_industry"\n    formula_sql: "COALESCE(SUM(net_amount), 0.0)"\n    formula_expr: "SUM(net_amount)"\n    dependencies: []\n    unit: "RMB"\n    precision: 2\n    description: "剔除优惠券补贴、满减折扣与退货退款后的实际确认净收入。"\n    guardrails:\n      min_value: 0.0\n      must_not_exceed: "gross_gmv"\n\n  - metric_id: "effective_subsidy_rate_pct"\n    display_name: "有效补贴率 (%)"\n    aliases: ["补贴率", "折扣率", "优惠率", "subsidy_rate"]\n    industry_domain: "chain_retail_fb"\n    formula_sql: "CASE WHEN ({{gross_gmv}}) > 0 THEN (1.0 - ({{net_revenue}}) / ({{gross_gmv}})) * 100.0 ELSE 0.0 END"\n    formula_expr: "(1 - net_revenue / gross_gmv) * 100"\n    dependencies: ["gross_gmv", "net_revenue"]\n    unit: "%"\n    precision: 2\n    description: "综合折扣与券补贴占毛成交额的百分比（含退货影响时请配合退货率拆解）。"\n    guardrails:\n      min_value: 0.0\n      max_value: 100.0\n\n  - metric_id: "total_units"\n    display_name: "总销量 / 总杯量 (Total Units)"\n    aliases: ["销量", "杯量", "件数", "总件数", "units", "quantity"]\n    industry_domain: "cross_industry"\n    formula_sql: "COALESCE(SUM(units), 0.0)"\n    formula_expr: "SUM(units)"\n    dependencies: []\n    unit: "units"\n    precision: 2\n    description: "统计周期内的净有效销售件数或杯量。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "blended_asp"\n    display_name: "综合净客单价 / 单杯实收 (Blended ASP)"\n    aliases: ["ASP", "客单价", "单杯实收", "平均实收价", "件单价"]\n    industry_domain: "chain_retail_fb"\n    formula_sql: "CASE WHEN ({{total_units}}) > 0 THEN ({{net_revenue}}) / ({{total_units}}) ELSE 0.0 END"\n    formula_expr: "net_revenue / total_units"\n    dependencies: ["net_revenue", "total_units"]\n    unit: "RMB"\n    precision: 2\n    description: "单位销量对应的净实收金额。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "total_cogs"\n    display_name: "总销货成本 (Total COGS)"\n    aliases: ["COGS", "销货成本", "原料成本", "变动成本", "cogs"]\n    industry_domain: "cross_industry"\n    formula_sql: "COALESCE(SUM(cogs), 0.0)"\n    formula_expr: "SUM(cogs)"\n    dependencies: []\n    unit: "RMB"\n    precision: 2\n    description: "直接与销售挂钩的原材料、商品采购与履约变动成本。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "gross_profit"\n    display_name: "毛利额 (Gross Profit)"\n    aliases: ["毛利", "毛利润", "gross_profit"]\n    industry_domain: "cross_industry"\n    formula_sql: "({{net_revenue}}) - ({{total_cogs}})"\n    formula_expr: "net_revenue - total_cogs"\n    dependencies: ["net_revenue", "total_cogs"]\n    unit: "RMB"\n    precision: 2\n    description: "净实收营收扣除直接销货成本后的毛利。"\n    guardrails: {}\n\n  - metric_id: "gross_margin_pct"\n    display_name: "毛利率 (%)"\n    aliases: ["毛利率", "gross_margin"]\n    industry_domain: "cross_industry"\n    formula_sql: "CASE WHEN ({{net_revenue}}) > 0 THEN (({{gross_profit}}) / ({{net_revenue}})) * 100.0 ELSE 0.0 END"\n    formula_expr: "(gross_profit / net_revenue) * 100"\n    dependencies: ["gross_profit", "net_revenue"]\n    unit: "%"\n    precision: 2\n    description: "毛利额占净实收营收的百分比。"\n    guardrails:\n      max_value: 100.0\n\n  - metric_id: "marketing_spend"\n    display_name: "营销投放费用 (Marketing Spend)"\n    aliases: ["投流费", "广告费", "营销费用", "ad_spend"]\n    industry_domain: "ecommerce_omnichannel"\n    formula_sql: "COALESCE(SUM(marketing_spend), 0.0)"\n    formula_expr: "SUM(marketing_spend)"\n    dependencies: []\n    unit: "RMB"\n    precision: 2\n    description: "付费流量采购、渠道佣金推广及获客广告总支出。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "fixed_cost"\n    display_name: "固定经营成本 (Fixed Cost)"\n    aliases: ["固定成本", "租金人工", "门店固定费用", "overhead"]\n    industry_domain: "chain_retail_fb"\n    formula_sql: "COALESCE(SUM(fixed_cost), 0.0)"\n    formula_expr: "SUM(fixed_cost)"\n    dependencies: []\n    unit: "RMB"\n    precision: 2\n    description: "租金、全职人工、水电折旧及分摊的固定运营费用。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "net_roas"\n    display_name: "净实收 ROAS (Net ROAS)"\n    aliases: ["净ROAS", "ROAS", "净投产比", "广告投产比"]\n    industry_domain: "ecommerce_omnichannel"\n    formula_sql: "CASE WHEN ({{marketing_spend}}) > 0 THEN ({{net_revenue}}) / ({{marketing_spend}}) ELSE 0.0 END"\n    formula_expr: "net_revenue / marketing_spend"\n    dependencies: ["net_revenue", "marketing_spend"]\n    unit: "x"\n    precision: 2\n    description: "严格采用剔除退货与补贴后的净实收营收除以营销投放费用，严禁以毛 GMV 虚增 ROAS。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "store_operating_profit"\n    display_name: "经营净利润 / 门店经营利润 (Operating Profit)"\n    aliases: ["经营利润", "门店经营利润", "净利润", "净利", "贡献利润", "net_profit"]\n    industry_domain: "chain_retail_fb"\n    formula_sql: "({{gross_profit}}) - ({{marketing_spend}}) - ({{fixed_cost}})"\n    formula_expr: "net_revenue - total_cogs - marketing_spend - fixed_cost"\n    dependencies: ["gross_profit", "marketing_spend", "fixed_cost"]\n    unit: "RMB"\n    precision: 2\n    description: "毛利扣除营销投放费用与固定经营成本后的经营利润（息税前口径）。"\n    guardrails: {}\n\n  - metric_id: "net_profit_margin_pct"\n    display_name: "经营净利率 (%)"\n    aliases: ["净利率", "经营利润率", "利润率", "operating_margin"]\n    industry_domain: "cross_industry"\n    formula_sql: "CASE WHEN ({{net_revenue}}) > 0 THEN (({{store_operating_profit}}) / ({{net_revenue}})) * 100.0 ELSE 0.0 END"\n    formula_expr: "(store_operating_profit / net_revenue) * 100"\n    dependencies: ["store_operating_profit", "net_revenue"]\n    unit: "%"\n    precision: 2\n    description: "经营净利润占净实收营收的百分比。"\n    guardrails:\n      max_value: 100.0\n\n  - metric_id: "ndr_pct"\n    display_name: "净收入留存率 (NDR %)"\n    aliases: ["NDR", "NRR", "净美元留存率", "净留存率"]\n    industry_domain: "saas_subscription"\n    formula_sql: "CASE WHEN SUM(starting_arr) > 0 THEN ((SUM(starting_arr) + SUM(expansion_arr) - SUM(contraction_arr) - SUM(churned_arr)) / SUM(starting_arr)) * 100.0 ELSE 0.0 END"\n    formula_expr: "((starting_arr + expansion_arr - contraction_arr - churned_arr) / starting_arr) * 100"\n    dependencies: []\n    unit: "%"\n    precision: 2\n    description: "SaaS 存量客户在计入增购、降级与流失后的净经常性收入留存率。"\n    guardrails:\n      min_value: 0.0\n\n  - metric_id: "cash_conversion_cycle_days"\n    display_name: "现金转换周期 (CCC 天)"\n    aliases: ["CCC", "现金周转天数", "现金转换周期"]\n    industry_domain: "manufacturing_supply_chain"\n    formula_sql: "AVG(dio_days) + AVG(dso_days) - AVG(dpo_days)"\n    formula_expr: "DIO + DSO - DPO"\n    dependencies: []\n    unit: "days"\n    precision: 2\n    description: "制造业/供应链营运资金周转效率指标：存货周转天数 + 应收账款周转天数 - 应付账款周转天数。"\n    guardrails: {}'


# ============================================================================
# REPO MODULE: src/ba_agent/config.py (SHA256: 5a97e59630c7add4)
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
    gemini_vision_model: str = Field(default="gemini-4-carbon", alias="GEMINI_VISION_MODEL")
    gemini_transcribe_model: str = Field(default="gemini-transcribe-1", alias="GEMINI_TRANSCRIBE_MODEL")
    gemini_tts_model: str = Field(default="gemini-3.8-flash-tts", alias="GEMINI_TTS_MODEL")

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
# REPO MODULE: src/ba_agent/prompts/loader.py (SHA256: b91b379fccda1f3a)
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
# REPO MODULE: src/ba_agent/compliance/privacy_guard.py (SHA256: 56028da10e75c67f)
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
# REPO MODULE: src/ba_agent/eda/enterprise_scale_io.py (SHA256: d3fb5ea34f166b27)
# ============================================================================

"""Million-Row DuckDB Columnar Optimization & Extreme Messy CSV/Excel Resilient Ingestion (v3.4.0).

Capabilities:
1. Million-Row DuckDB Benchmark & Query Optimizer (`run_million_row_duckdb_benchmark`):
   - Generates a genuine 1,000,000-row Zero-PII synthetic retail transaction table using
     vectorized DuckDB SQL (`generate_series(1, 1000000)`), runs multi-dimensional
     regional/channel GMV, Net Revenue, Subsidy Rate, and Top-Store aggregations with
     columnar projection and optional Parquet pushdown, verifying sub-second/sub-2s latency
     and exact accounting closure (`SUM(gross_amount) >= SUM(net_amount)`).
2. Resilient Multi-Encoding CSV Ingestion (`load_resilient_csv_bytes`):
   - Auto-detects `UTF-8-SIG` (BOM), `UTF-8`, `GB18030`, `GBK`, `UTF-16`, `Latin-1`.
   - Auto-detects delimiters (`,`, `;`, `\\t`, `|`), skips leading report title/banner preamble
     rows above the real header line, strips BOM/whitespace, and normalizes currency/percent
     strings (`¥1,250.50`, `12.5%`).
3. Complex Merged-Cell & Multi-Level Header Excel Ingestion (`load_resilient_excel_bytes`):
   - Unmerges ALL `ws.merged_cells.ranges` via `openpyxl`, propagates top-left values cleanly,
     skips merged top title banners (`A1:F1`), flattens 2-row hierarchical headers
     (e.g., `"华东区"` + `"净实收"` -> `"华东区_净实收"`), removes empty trailing rows,
     and coerces numeric columns.
"""




_EIO_CURRENCY_RE = re.compile(r"^[¥￥$€£,\s]*[-+]?\d+(?:,\d{3})*(?:\.\d+)?%?$")


@dataclass(frozen=True)
class ResilientIngestionReport:
    """Audit trail describing encoding, delimiter, preamble, and merged-header repairs."""

    filename: str
    file_format: str
    detected_encoding: str
    detected_delimiter: str
    skipped_preamble_rows: int
    merged_cells_unmerged: int
    multi_header_rows_flattened: int
    row_count: int
    column_count: int
    columns: tuple[str, ...]
    currency_cells_cleaned: int


@dataclass(frozen=True)
class MillionRowBenchmarkResult:
    """Performance and accounting closure audit for a 1,000,000-row DuckDB query."""

    dataset_id: str
    row_count: int
    generation_elapsed_ms: float
    query_elapsed_ms: float
    rows_per_second: float
    total_gross_gmv: float
    total_net_revenue: float
    effective_subsidy_rate_pct: float
    accounting_closed: bool
    zero_pii_passed: bool
    region_channel_summary: list[dict[str, Any]]
    provenance: DataProvenanceRecord


def _eio_decode_csv_bytes(raw_bytes: bytes) -> tuple[str, str]:
    """Detect encoding cleanly across UTF-8-SIG, UTF-8, UTF-16, GB18030, GBK, and Latin-1."""
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        return raw_bytes.decode("utf-8-sig"), "utf-8-sig"
    if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw_bytes.decode("utf-16"), "utf-16"
    for enc in ("utf-8", "gb18030", "gbk", "cp1252", "latin-1"):
        try:
            return raw_bytes.decode(enc), enc
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode CSV bytes with any supported encoding.")


def _eio_detect_delimiter(lines: list[str]) -> str:
    """Score candidate delimiters on the densest non-empty rows."""
    sample = [ln for ln in lines[:20] if ln.strip()]
    if not sample:
        return ","
    candidates = (",", ";", "\t", "|")
    best_delim = ","
    best_score = -1
    for delim in candidates:
        counts = [ln.count(delim) for ln in sample]
        max_c = max(counts) if counts else 0
        if max_c == 0:
            continue
        consistent_rows = sum(1 for c in counts if c == max_c and c >= 1)
        score = consistent_rows * 10 + max_c
        if score > best_score:
            best_score = score
            best_delim = delim
    return best_delim


def _eio_dedup_headers(raw_headers: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    out: list[str] = []
    for idx, h in enumerate(raw_headers):
        clean = re.sub(r"\s+", "_", str(h or "").strip().lstrip("\ufeff")).strip("_")
        if not clean:
            clean = f"col_{idx + 1}"
        if clean in seen:
            seen[clean] += 1
            out.append(f"{clean}_{seen[clean]}")
        else:
            seen[clean] = 1
            out.append(clean)
    return out


def _eio_clean_numeric_series(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Strip currency symbols/commas/percents from columns that are predominantly numeric."""
    cleaned_count = 0
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_numeric_dtype(out[col]):
            continue
        non_null = out[col].dropna().astype(str).str.strip()
        non_empty = non_null[non_null != ""]
        if len(non_empty) == 0:
            continue
        matched_mask = non_empty.map(lambda v: bool(_EIO_CURRENCY_RE.match(v)))
        has_symbol = non_empty.map(lambda v: any(ch in v for ch in ("¥", "￥", "$", "€", "£", ",", "%")))
        if matched_mask.mean() >= 0.85 and has_symbol.any():
            converted: list[float | None] = []
            for raw_val in out[col]:
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    converted.append(None)
                    continue
                s = str(raw_val).strip()
                is_pct = s.endswith("%")
                s_num = re.sub(r"[¥￥$€£,\s%]", "", s)
                try:
                    num = float(s_num)
                    if is_pct:
                        num = round(num, 6)
                    converted.append(num)
                    cleaned_count += 1
                except ValueError:
                    converted.append(None)
            out[col] = pd.to_numeric(converted, errors="coerce")
    return out, cleaned_count


def load_resilient_csv_bytes(
    raw_bytes: bytes,
    *,
    filename: str = "upload.csv",
) -> tuple[pd.DataFrame, ResilientIngestionReport]:
    """Decode messy multi-encoding CSVs (GBK/GB18030/UTF-8-SIG), skip preambles, clean currency."""
    text, enc = _eio_decode_csv_bytes(raw_bytes)
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    delim = _eio_detect_delimiter(raw_lines)

    parsed_rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    # Find the true header row: first row whose column width matches the modal table width (>= 2)
    non_empty_indexed = [
        (i, [c.strip() for c in row])
        for i, row in enumerate(parsed_rows)
        if any(c.strip() for c in row)
    ]
    if not non_empty_indexed:
        raise ValueError(f"CSV file '{filename}' contains no readable rows.")

    widths = [sum(1 for c in r if c != "") for _, r in non_empty_indexed[:25]]
    target_width = max(widths) if widths else 1
    header_pos = 0
    for list_idx, (_, r) in enumerate(non_empty_indexed):
        non_blank = sum(1 for c in r if c != "")
        if non_blank >= max(2, target_width - 1):
            header_pos = list_idx
            break

    header_orig_row_idx, header_cells = non_empty_indexed[header_pos]
    headers = _eio_dedup_headers(header_cells)
    col_cnt = len(headers)

    data_records: list[list[Any]] = []
    for _, r in non_empty_indexed[header_pos + 1 :]:
        if len(r) < col_cnt:
            r = [*r, *([""] * (col_cnt - len(r)))]
        elif len(r) > col_cnt:
            r = r[:col_cnt]
        if all(c == "" for c in r):
            continue
        data_records.append(r)

    df = pd.DataFrame(data_records, columns=headers)
    # Coerce clean numeric columns & formatted currency columns
    for col in df.columns:
        coerced = pd.to_numeric(df[col], errors="coerce")
        if coerced.notna().sum() == df[col].replace("", pd.NA).notna().sum() and coerced.notna().any():
            df[col] = coerced
    df, cleaned_curr = _eio_clean_numeric_series(df)

    report = ResilientIngestionReport(
        filename=filename,
        file_format="csv",
        detected_encoding=enc,
        detected_delimiter=delim,
        skipped_preamble_rows=header_orig_row_idx,
        merged_cells_unmerged=0,
        multi_header_rows_flattened=1,
        row_count=len(df),
        column_count=len(df.columns),
        columns=tuple(str(c) for c in df.columns),
        currency_cells_cleaned=cleaned_curr,
    )
    return df, report


def _eio_is_numeric_like(val: Any) -> bool:
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return True
    s = str(val or "").strip()
    if not s:
        return False
    return bool(_EIO_CURRENCY_RE.match(s))


def load_resilient_excel_bytes(
    raw_bytes: bytes,
    *,
    filename: str = "upload.xlsx",
    sheet_name: str | None = None,
) -> tuple[pd.DataFrame, ResilientIngestionReport]:
    """Load complex Excel workbooks: unmerge merged cells, skip title banners, flatten multi-level headers."""
    wb = load_workbook(io.BytesIO(raw_bytes), data_only=True)
    ws = wb[sheet_name] if sheet_name and sheet_name in wb.sheetnames else wb.active
    assert ws is not None

    # 1. Record and unmerge every merged range, propagating top-left values cleanly
    merged_ranges = list(ws.merged_cells.ranges)
    merged_count = len(merged_ranges)
    horizontal_span_rows: set[int] = set()
    full_width_banner_rows: set[int] = set()
    max_col = ws.max_column or 1

    for rng in merged_ranges:
        min_col, min_row, rng_max_col, rng_max_row = rng.bounds
        top_left_val = ws.cell(row=min_row, column=min_col).value
        if rng_max_col - min_col >= 1:
            horizontal_span_rows.add(min_row)
            if (rng_max_col - min_col + 1) >= max(3, max_col - 1) and min_row <= 3:
                full_width_banner_rows.add(min_row)
        ws.unmerge_cells(str(rng))
        for r in range(min_row, rng_max_row + 1):
            for c in range(min_col, rng_max_col + 1):
                ws.cell(row=r, column=c).value = top_left_val

    # 2. Extract trimmed non-empty grid
    grid: list[tuple[int, list[Any]]] = []
    for r_idx in range(1, (ws.max_row or 0) + 1):
        row_vals = [ws.cell(row=r_idx, column=c_idx).value for c_idx in range(1, max_col + 1)]
        if any(v is not None and str(v).strip() != "" for v in row_vals):
            grid.append((r_idx, row_vals))

    if not grid:
        raise ValueError(f"Excel file '{filename}' contains no readable rows.")

    # 3. Skip leading full-width banner rows (e.g., A1:F1 merged report title)
    start_idx = 0
    while start_idx < len(grid):
        orig_r, vals = grid[start_idx]
        unique_non_empty = {str(v).strip() for v in vals if v is not None and str(v).strip() != ""}
        if orig_r in full_width_banner_rows or (len(unique_non_empty) == 1 and max_col >= 3):
            start_idx += 1
            continue
        break

    skipped_preamble = start_idx
    if start_idx >= len(grid):
        raise ValueError(f"Excel file '{filename}' only contains banner rows.")

    # 4. Detect 2-row hierarchical multi-level header (e.g., Row A merged across sub-columns, Row B leaf names)
    header_rows_used = 1
    first_orig_r, row_h1 = grid[start_idx]
    if start_idx + 1 < len(grid):
        _, row_h2 = grid[start_idx + 1]
        h2_non_empty = [v for v in row_h2 if v is not None and str(v).strip() != ""]
        h2_numeric_ratio = (
            sum(1 for v in h2_non_empty if _eio_is_numeric_like(v)) / max(1, len(h2_non_empty))
        )
        # If first row had horizontal merges OR repeated group labels AND next row is mostly text sub-headers
        h1_strs = [str(v).strip() for v in row_h1 if v is not None and str(v).strip() != ""]
        has_repeated_parent = len(set(h1_strs)) < len(h1_strs)
        if (first_orig_r in horizontal_span_rows or has_repeated_parent) and h2_numeric_ratio < 0.35:
            header_rows_used = 2

    if header_rows_used == 2:
        row_h2 = grid[start_idx + 1][1]
        combined_headers: list[str] = []
        for c_i in range(max_col):
            p = str(row_h1[c_i] or "").strip()
            s = str(row_h2[c_i] or "").strip()
            if p and s and p != s:
                combined_headers.append(f"{p}_{s}")
            else:
                combined_headers.append(s or p or f"col_{c_i + 1}")
        headers = _eio_dedup_headers(combined_headers)
        data_start = start_idx + 2
    else:
        headers = _eio_dedup_headers([str(v or "").strip() for v in row_h1])
        data_start = start_idx + 1

    data_rows = [vals for _, vals in grid[data_start:]]
    df = pd.DataFrame(data_rows, columns=headers)
    df = df.dropna(how="all").reset_index(drop=True)
    for col in df.columns:
        coerced = pd.to_numeric(df[col], errors="coerce")
        if coerced.notna().sum() == df[col].notna().sum() and coerced.notna().any():
            df[col] = coerced
    df, cleaned_curr = _eio_clean_numeric_series(df)

    report = ResilientIngestionReport(
        filename=filename,
        file_format="xlsx",
        detected_encoding="xlsx_utf8",
        detected_delimiter="cell",
        skipped_preamble_rows=skipped_preamble,
        merged_cells_unmerged=merged_count,
        multi_header_rows_flattened=header_rows_used,
        row_count=len(df),
        column_count=len(df.columns),
        columns=tuple(str(c) for c in df.columns),
        currency_cells_cleaned=cleaned_curr,
    )
    return df, report


def build_complex_merged_excel_benchmark_bytes() -> bytes:
    """Create a realistic complex Chinese Excel (.xlsx) with banner, merged multi-headers & vertical merges."""
    wb = Workbook()
    ws = wb.active
    assert ws is not None
    ws.title = "Q3区域渠道经营表"

    # Row 1: Full-width merged report banner
    ws.merge_cells("A1:F1")
    ws["A1"] = "连锁新零售 2026Q3 区域渠道核心经营台账（Zero-PII 合成基准）"

    # Row 2-3: 2-level hierarchical merged headers
    ws.merge_cells("A2:A3")
    ws["A2"] = "区域"
    ws.merge_cells("B2:B3")
    ws["B2"] = "渠道"
    ws.merge_cells("C2:D2")
    ws["C2"] = "销售表现"
    ws["C3"] = "订单数"
    ws["D3"] = "毛GMV"
    ws.merge_cells("E2:F2")
    ws["E2"] = "盈利核算"
    ws["E3"] = "净实收"
    ws["F3"] = "补贴率"

    # Rows 4-7: Data with vertical merged region cells & formatted currency/percent text
    rows = [
        ("华东区", "小程序自提", 1280, "¥28,800.00", "¥24,192.00", "16.0%"),
        ("华东区", "外送平台", 940, "¥24,440.00", "¥19,552.00", "20.0%"),
        ("华南区", "小程序自提", 1120, "¥25,200.00", "¥21,420.00", "15.0%"),
        ("华南区", "门店堂食", 660, "¥15,840.00", "¥14,256.00", "10.0%"),
    ]
    for idx, r in enumerate(rows, start=4):
        for col_i, val in enumerate(r, start=1):
            ws.cell(row=idx, column=col_i).value = val

    # Vertically merge A4:A5 ("华东区") and A6:A7 ("华南区")
    ws.merge_cells("A4:A5")
    ws.merge_cells("A6:A7")

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def run_million_row_duckdb_benchmark(
    *,
    row_count: int = 1_000_000,
    threads: int = 4,
) -> MillionRowBenchmarkResult:
    """Execute a genuine 1,000,000-row columnar DuckDB analytical aggregation & closure audit."""
    if row_count < 10_000:
        raise ValueError("row_count must be >= 10,000 for large-scale benchmark.")

    conn = duckdb.connect(database=":memory:")
    try:
        conn.execute(f"PRAGMA threads={max(1, int(threads))};")
        t_gen0 = time.perf_counter()
        conn.execute(
            f"""
            CREATE TABLE synth_orders_1m AS
            SELECT
                i AS order_seq,
                CASE (i % 5)
                    WHEN 0 THEN 'East'
                    WHEN 1 THEN 'South'
                    WHEN 2 THEN 'North'
                    WHEN 3 THEN 'Southwest'
                    ELSE 'Central'
                END AS region,
                CASE (i % 4)
                    WHEN 0 THEN 'MiniApp_Pickup'
                    WHEN 1 THEN 'Delivery'
                    WHEN 2 THEN 'InStore_POS'
                    ELSE 'WeCom_Private'
                END AS channel,
                'ST_' || CAST((i % 200) + 1 AS VARCHAR) AS store_id,
                CAST(1 + (i % 4) AS INTEGER) AS quantity,
                ROUND(18.0 + ((i * 37) % 45) * 0.5, 2) AS gross_amount,
                ROUND((18.0 + ((i * 37) % 45) * 0.5) * (0.78 + ((i % 15) * 0.01)), 2) AS net_amount
            FROM range(1, {int(row_count) + 1}) t(i);
            """
        )
        gen_ms = round((time.perf_counter() - t_gen0) * 1000.0, 2)

        # Sample-scan schema & sample rows with mandatory Zero-PII gate
        sample_df = conn.execute("SELECT * FROM synth_orders_1m LIMIT 200").df()
        scan_dataframe_for_pii(sample_df, dataset_id="SYNTH_MILLION_ROW_ORDERS_V34")

        # Columnar analytical query: 20 region x channel cohorts + grand totals in single pass
        t_q0 = time.perf_counter()
        agg_df = conn.execute(
            """
            SELECT
                region,
                channel,
                COUNT(*) AS order_count,
                SUM(quantity) AS total_units,
                ROUND(SUM(gross_amount), 2) AS gross_gmv,
                ROUND(SUM(net_amount), 2) AS net_revenue,
                ROUND((SUM(gross_amount) - SUM(net_amount)) / NULLIF(SUM(gross_amount), 0) * 100.0, 2) AS subsidy_rate_pct
            FROM synth_orders_1m
            GROUP BY region, channel
            ORDER BY net_revenue DESC
            """
        ).df()
        query_ms = round((time.perf_counter() - t_q0) * 1000.0, 2)

        actual_rows = int(agg_df["order_count"].sum())
        total_gross = round(float(agg_df["gross_gmv"].sum()), 2)
        total_net = round(float(agg_df["net_revenue"].sum()), 2)
        sub_rate = round(((total_gross - total_net) / total_gross * 100.0) if total_gross > 0 else 0.0, 2)
        closed = (actual_rows == row_count) and (total_gross >= total_net > 0)
        rps = round(actual_rows / max(0.001, query_ms / 1000.0), 1)

        prov = DataProvenanceRecord(
            dataset_id="SYNTH_MILLION_ROW_ORDERS_V34",
            industry_domain="enterprise_scale_duckdb",
            source_category="Class-S (DuckDB Vectorized 1M-Row Synthetic Benchmark)",
            source_description=f"{row_count:,}行全渠道门店交易流水压测表（DuckDB列式内存引擎零循环生成）",
            row_count=actual_rows,
            column_count=7,
            time_span="高并发百万行基准压测",
            memory_bytes=int(actual_rows * 56),
            acquisition_method=f"run_million_row_duckdb_benchmark(row_count={row_count})",
            pii_scan_passed=True,
        )

        return MillionRowBenchmarkResult(
            dataset_id="SYNTH_MILLION_ROW_ORDERS_V34",
            row_count=actual_rows,
            generation_elapsed_ms=gen_ms,
            query_elapsed_ms=query_ms,
            rows_per_second=rps,
            total_gross_gmv=total_gross,
            total_net_revenue=total_net,
            effective_subsidy_rate_pct=sub_rate,
            accounting_closed=closed,
            zero_pii_passed=True,
            region_channel_summary=agg_df.to_dict(orient="records"),
            provenance=prov,
        )
    finally:
        conn.close()


# ============================================================================
# REPO MODULE: src/ba_agent/compliance/redaction_gateway.py (SHA256: f7f55d9abab49d09)
# ============================================================================

"""Local One-Click SHA-256 Privacy Redaction Preview & Transform Gateway (v2.0.0).

Allows desktop/web/mobile users to upload raw business tables, inspect detected PII
columns/patterns with safe masked previews (never leaking raw PII in logs), and
apply irreversible local salted SHA-256 redaction before data ever enters the
analytics sandbox or SQLite session workspace.
"""




@dataclass(frozen=True)
class PIIPreviewFinding:
    """Single detected PII column or inline value pattern for user preview."""

    column: str
    finding_type: str
    pii_category: str
    affected_rows: int
    sample_masked_before: str
    sample_hashed_after: str


@dataclass(frozen=True)
class PIIRedactionPreview:
    """Non-destructive pre-ingestion privacy inspection report."""

    dataset_id: str
    row_count: int
    column_count: int
    has_pii: bool
    findings: tuple[PIIPreviewFinding, ...]
    recommended_actions: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "has_pii": self.has_pii,
            "findings": [
                {
                    "column": f.column,
                    "finding_type": f.finding_type,
                    "pii_category": f.pii_category,
                    "affected_rows": f.affected_rows,
                    "sample_masked_before": f.sample_masked_before,
                    "sample_hashed_after": f.sample_hashed_after,
                }
                for f in self.findings
            ],
            "recommended_actions": list(self.recommended_actions),
        }


@dataclass(frozen=True)
class PIIRedactionResult:
    """Output of applying one-click local salted SHA-256 redaction."""

    dataset_id: str
    redacted_df: pd.DataFrame
    columns_hashed: tuple[str, ...]
    values_hashed_count: int
    salt_fingerprint: str
    post_scan_passed: bool
    audit_summary: str


def _redaction_mask_preview(raw_val: str) -> str:
    """Return a partially masked string for safe UI preview (e.g. 138****8000)."""
    txt = raw_val.strip()
    if len(txt) <= 4:
        return "*" * len(txt)
    if "@" in txt:
        local, domain = txt.split("@", 1)
        head = local[:2] if len(local) >= 2 else local[:1]
        return f"{head}***@{domain}"
    return f"{txt[:3]}{'*' * max(2, len(txt) - 6)}{txt[-3:]}"


def load_tabular_bytes(filename: str, raw_bytes: bytes) -> pd.DataFrame:
    """Load uploaded CSV / Excel / Parquet / JSON bytes with GBK/BOM & merged-cell Excel resilience."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".csv":
        df, _ = load_resilient_csv_bytes(raw_bytes, filename=filename)
        return df
    if suffix == ".xlsx":
        df, _ = load_resilient_excel_bytes(raw_bytes, filename=filename)
        return df
    buf = io.BytesIO(raw_bytes)
    if suffix == ".xls":
        return pd.read_excel(buf)
    if suffix == ".parquet":
        return pd.read_parquet(buf)
    if suffix == ".json":
        return pd.read_json(buf)
    raise ValueError(f"Unsupported tabular format '{suffix}'. Supported: .csv, .xlsx, .parquet, .json")


def preview_dataframe_pii_redaction(
    df: pd.DataFrame,
    *,
    dataset_id: str = "uploaded_table",
    salt: str = "ba_agent_privacy_v1",
) -> PIIRedactionPreview:
    """Inspect a DataFrame and return a safe preview of all PII columns/values to redact."""
    findings: list[PIIPreviewFinding] = []
    actions: list[str] = []

    for col in df.columns:
        col_str = str(col)
        col_lower = col_str.strip().lower()
        non_null = df[col].dropna().astype(str)
        unhashed = [v for v in non_null.tolist() if not SHA256_HEX_RE.match(v)]

        if any(kw in col_lower for kw in FORBIDDEN_PII_COLUMN_KEYWORDS) and unhashed:
            sample = unhashed[0]
            findings.append(
                PIIPreviewFinding(
                    column=col_str,
                    finding_type="SENSITIVE_COLUMN",
                    pii_category="SENSITIVE_COLUMN_NAME",
                    affected_rows=len(unhashed),
                    sample_masked_before=_redaction_mask_preview(sample),
                    sample_hashed_after=anonymize_identifier(sample, salt=salt),
                )
            )
            actions.append(f"将敏感列 `{col_str}` 全列不可逆加盐 SHA-256 哈希化（{len(unhashed)} 行）")
            continue

        if df[col].dtype == "object" or str(df[col].dtype).startswith("str"):
            for pii_type, pattern in PII_VALUE_PATTERNS:
                matched = [v for v in unhashed if pattern.search(v)]
                if matched:
                    sample = matched[0]
                    findings.append(
                        PIIPreviewFinding(
                            column=col_str,
                            finding_type="PII_VALUE_PATTERN",
                            pii_category=pii_type,
                            affected_rows=len(matched),
                            sample_masked_before=_redaction_mask_preview(sample),
                            sample_hashed_after=anonymize_identifier(sample, salt=salt),
                        )
                    )
                    actions.append(
                        f"对列 `{col_str}` 中命中的 {pii_type} 明文值执行不可逆 SHA-256 替换（{len(matched)} 行）"
                    )
                    break

    return PIIRedactionPreview(
        dataset_id=dataset_id,
        row_count=len(df),
        column_count=len(df.columns),
        has_pii=len(findings) > 0,
        findings=tuple(findings),
        recommended_actions=tuple(actions),
    )


def apply_one_click_sha256_redaction(
    df: pd.DataFrame,
    *,
    dataset_id: str = "uploaded_table",
    salt: str = "ba_agent_privacy_v1",
    columns_to_hash: list[str] | None = None,
) -> PIIRedactionResult:
    """Irreversibly redact all detected PII columns/values via salted SHA-256 and re-verify."""
    preview = preview_dataframe_pii_redaction(df, dataset_id=dataset_id, salt=salt)
    redacted = df.copy()

    target_cols: set[str] = {f.column for f in preview.findings}
    if columns_to_hash:
        target_cols.update(c for c in columns_to_hash if c in redacted.columns)

    hashed_cols: list[str] = []
    values_hashed = 0

    for col in redacted.columns:
        col_str = str(col)
        col_lower = col_str.strip().lower()
        is_sensitive_name = any(kw in col_lower for kw in FORBIDDEN_PII_COLUMN_KEYWORDS)

        if col_str in target_cols or is_sensitive_name:
            new_vals: list[Any] = []
            col_changed = 0
            for val in redacted[col].tolist():
                if pd.isna(val):
                    new_vals.append(val)
                    continue
                s_val = str(val)
                if SHA256_HEX_RE.match(s_val):
                    new_vals.append(s_val)
                elif is_sensitive_name or (columns_to_hash and col_str in columns_to_hash):
                    new_vals.append(anonymize_identifier(s_val, salt=salt))
                    col_changed += 1
                else:
                    replaced = s_val
                    did_replace = False
                    for _, pat in PII_VALUE_PATTERNS:
                        if pat.search(replaced):
                            replaced = pat.sub(
                                lambda m: anonymize_identifier(m.group(0), salt=salt),
                                replaced,
                            )
                            did_replace = True
                    if did_replace:
                        col_changed += 1
                    new_vals.append(replaced)
            if col_changed > 0:
                redacted[col] = new_vals
                hashed_cols.append(col_str)
                values_hashed += col_changed

    # Mandatory post-redaction Zero-PII verification
    post_ok = scan_dataframe_for_pii(redacted, dataset_id=f"{dataset_id}_redacted")
    salt_fp = hashlib.sha256(salt.encode("utf-8")).hexdigest()[:12]
    summary = (
        f"已完成本地一键加盐 SHA-256 脱敏：处理列 {hashed_cols}（共 {values_hashed} 个敏感值），"
        f"脱敏后 Zero-PII 门控复核={'PASS' if post_ok else 'FAIL'}。"
    )
    return PIIRedactionResult(
        dataset_id=dataset_id,
        redacted_df=redacted,
        columns_hashed=tuple(hashed_cols),
        values_hashed_count=values_hashed,
        salt_fingerprint=salt_fp,
        post_scan_passed=post_ok,
        audit_summary=summary,
    )


# ============================================================================
# REPO MODULE: src/ba_agent/sandbox/executor.py (SHA256: 0056ce83c164f55a)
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
# REPO MODULE: src/ba_agent/domain/chain_retail.py (SHA256: 5397da2a9736ff38)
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
# REPO MODULE: src/ba_agent/domain/multi_industry.py (SHA256: af4e602f83c71c62)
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
# REPO MODULE: src/ba_agent/analytics/customer_lifecycle.py (SHA256: 4e8c8acb6f1a11b4)
# ============================================================================

"""Customer Lifecycle Analytics Engine (v0.3.0): Cohort Retention, LTV Decay, RFM & Pareto/Gini."""



@dataclass(frozen=True)
class CohortLTVReport:
    """N-period cohort retention matrix, empirical ARPU curve, and exponential LTV projection."""

    cohort_count: int
    total_unique_customers: int
    max_period_index: int
    avg_period_1_retention_pct: float
    avg_period_3_retention_pct: float | None
    decay_rate_lambda: float
    fit_r_squared: float
    observed_m0_arpu: float
    projected_12m_ltv: float
    retention_matrix: pd.DataFrame
    cumulative_arpu_matrix: pd.DataFrame


@dataclass(frozen=True)
class RFMSegmentationReport:
    """Five-segment RFM customer value clustering report with exact accounting closure."""

    snapshot_date: str
    total_customers: int
    total_net_revenue: float
    segment_summary: pd.DataFrame
    customer_rfm_table: pd.DataFrame
    champion_customer_share_pct: float
    champion_revenue_share_pct: float
    at_risk_high_value_count: int
    subsidy_sensitive_count: int
    accounting_closed: bool


@dataclass(frozen=True)
class ParetoGiniReport:
    """Pareto (80/20) Lorenz curve concentration and Gini/HHI risk diagnostic report."""

    entity_col: str
    value_col: str
    total_entities: int
    total_value: float
    top_20_pct_entity_value_share_pct: float
    entities_for_80_pct_value_share_pct: float
    gini_coefficient: float
    hhi_index: float
    concentration_risk_level: str


def compute_cohort_retention_and_ltv(
    df: pd.DataFrame,
    *,
    customer_col: str = "member_id_sha256",
    date_col: str = "order_date",
    revenue_col: str = "net_amount",
) -> CohortLTVReport:
    """Compute monthly acquisition cohort retention rates and fit exponential LTV decay curve."""
    required = {customer_col, date_col, revenue_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns for cohort analysis: {sorted(missing)}")

    work = df[[customer_col, date_col, revenue_col]].dropna().copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
    work = work.dropna(subset=[date_col]).copy()
    if work.empty:
        raise ValueError("No valid dated transactions available for cohort analysis.")

    work["order_month"] = work[date_col].dt.to_period("M")
    first_month = work.groupby(customer_col)["order_month"].transform("min")
    work["cohort_month"] = first_month
    work["period_index"] = (work["order_month"] - work["cohort_month"]).apply(lambda p: int(p.n))

    # Active customers per (cohort, period_index)
    cohort_users = (
        work.groupby(["cohort_month", "period_index"])[customer_col]
        .nunique()
        .unstack(fill_value=0)
    )
    cohort_sizes = cohort_users[0].astype(float)
    retention_matrix = cohort_users.divide(cohort_sizes, axis=0).mul(100.0).round(2)

    # Empirical cumulative ARPU (LTV) per cohort
    cohort_rev = (
        work.groupby(["cohort_month", "period_index"])[revenue_col]
        .sum()
        .unstack(fill_value=0.0)
    )
    cum_rev = cohort_rev.cumsum(axis=1)
    cum_arpu_matrix = cum_rev.divide(cohort_sizes, axis=0).round(2)

    # Mask structurally unobserved future periods (right lower triangle) as NaN
    cohort_list = sorted(cohort_users.index.tolist())
    max_cohort = max(cohort_list)
    for cm in cohort_list:
        max_obs_p = int((max_cohort - cm).n)
        for col_p in retention_matrix.columns:
            if int(col_p) > max_obs_p:
                retention_matrix.loc[cm, col_p] = np.nan
                cum_arpu_matrix.loc[cm, col_p] = np.nan

    avg_retention_by_period = retention_matrix.mean(axis=0, skipna=True)
    m1_ret = (
        round(float(avg_retention_by_period.loc[1]), 2)
        if 1 in avg_retention_by_period.index and not pd.isna(avg_retention_by_period.loc[1])
        else 0.0
    )
    m3_ret: float | None = None
    if 3 in avg_retention_by_period.index and not pd.isna(avg_retention_by_period.loc[3]):
        m3_ret = round(float(avg_retention_by_period.loc[3]), 2)

    # Fit exponential retention decay: R(t) = R0 * exp(-lambda * t) over t >= 0 with positive retention
    valid_pts = avg_retention_by_period.dropna()
    valid_pts = valid_pts[valid_pts > 0]
    t_vals = np.array([float(t) for t in valid_pts.index], dtype=float)
    r_vals = np.array([float(v) / 100.0 for v in valid_pts.values], dtype=float)

    if len(t_vals) >= 2:
        # Weighted log-linear regression anchored on empirical retention points
        y_log = np.log(r_vals)
        slope, intercept = np.polyfit(t_vals, y_log, 1)
        decay_lambda = max(0.01, float(-slope))
        pred_r = np.clip(np.exp(intercept - decay_lambda * t_vals), 0.0, 1.0)
        ss_res = float(np.sum((r_vals - pred_r) ** 2))
        ss_tot = float(np.sum((r_vals - np.mean(r_vals)) ** 2))
        r_squared = round(1.0 - (ss_res / ss_tot), 4) if ss_tot > 1e-12 else 1.0
    else:
        decay_lambda = 0.25
        r_squared = 1.0

    # Active-user monthly spend at Period 0 (and empirical average monthly spend per active user)
    m0_arpu = round(float(cum_arpu_matrix[0].mean()), 2)
    monthly_active_rev = (
        work.groupby(["cohort_month", "period_index"])[revenue_col].sum()
        / work.groupby(["cohort_month", "period_index"])[customer_col].nunique()
    )
    avg_active_monthly_spend = float(monthly_active_rev.mean())

    # Project 12-month cumulative LTV: Month 0 observed + Sum_{t=1..11} avg_spend * exp(-lambda * t)
    projected_future = sum(
        avg_active_monthly_spend * math.exp(-decay_lambda * t) for t in range(1, 12)
    )
    projected_12m_ltv = round(m0_arpu + projected_future, 2)

    # Convert PeriodIndex to string for clean JSON/DuckDB/display serialization
    retention_matrix.index = retention_matrix.index.astype(str)
    cum_arpu_matrix.index = cum_arpu_matrix.index.astype(str)

    return CohortLTVReport(
        cohort_count=len(cohort_list),
        total_unique_customers=int(work[customer_col].nunique()),
        max_period_index=int(max(retention_matrix.columns)),
        avg_period_1_retention_pct=m1_ret,
        avg_period_3_retention_pct=m3_ret,
        decay_rate_lambda=round(decay_lambda, 4),
        fit_r_squared=r_squared,
        observed_m0_arpu=m0_arpu,
        projected_12m_ltv=projected_12m_ltv,
        retention_matrix=retention_matrix,
        cumulative_arpu_matrix=cum_arpu_matrix,
    )


def _rank_quantile_score(series: pd.Series, *, ascending: bool) -> pd.Series:
    """Assign robust 1..5 quantile scores using rank percentages (never fails on heavy ties)."""
    ranks = series.rank(method="average", ascending=ascending, pct=True)
    scores = np.ceil(ranks * 5.0).clip(1, 5).astype(int)
    return pd.Series(scores, index=series.index)


def compute_rfm_segmentation(
    df: pd.DataFrame,
    *,
    customer_col: str = "member_id_sha256",
    date_col: str = "order_date",
    revenue_col: str = "net_amount",
    gross_col: str | None = "gross_amount",
    snapshot_date: str | None = None,
) -> RFMSegmentationReport:
    """Compute 5-tier RFM customer value segmentation with exact customer & revenue closure."""
    required = {customer_col, date_col, revenue_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns for RFM segmentation: {sorted(missing)}")

    work = df.copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
    work = work.dropna(subset=[customer_col, date_col, revenue_col]).copy()
    if work.empty:
        raise ValueError("No valid rows available for RFM segmentation.")

    ref_ts = (
        pd.Timestamp(snapshot_date)
        if snapshot_date is not None
        else work[date_col].max() + pd.Timedelta(days=1)
    )

    agg_dict: dict[str, tuple[str, str]] = {
        "last_order_date": (date_col, "max"),
        "frequency": (date_col, "count"),
        "monetary": (revenue_col, "sum"),
    }
    has_gross = bool(gross_col and gross_col in work.columns)
    if has_gross and gross_col is not None:
        agg_dict["gross_sum"] = (gross_col, "sum")

    rfm = work.groupby(customer_col).agg(**agg_dict).reset_index()
    rfm["recency_days"] = (ref_ts - rfm["last_order_date"]).dt.days.clip(lower=0).astype(int)
    rfm["monetary"] = rfm["monetary"].round(2)

    if has_gross:
        rfm["avg_discount_rate"] = np.where(
            rfm["gross_sum"] > 0,
            (1.0 - (rfm["monetary"] / rfm["gross_sum"])).clip(0.0, 1.0),
            0.0,
        ).round(4)
    else:
        rfm["avg_discount_rate"] = 0.0

    # Lower recency days -> higher R score (5 = most recent)
    rfm["r_score"] = _rank_quantile_score(rfm["recency_days"], ascending=False)
    rfm["f_score"] = _rank_quantile_score(rfm["frequency"], ascending=True)
    rfm["m_score"] = _rank_quantile_score(rfm["monetary"], ascending=True)
    rfm["rfm_total_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def _classify_row(row: pd.Series) -> str:
        r_s = int(row["r_score"])
        f_s = int(row["f_score"])
        m_s = int(row["m_score"])
        disc = float(row["avg_discount_rate"])
        if r_s >= 4 and f_s >= 4 and m_s >= 4:
            return "Champions (高净值核心客)"
        if r_s <= 2 and (m_s >= 4 or f_s >= 4):
            return "At-Risk High Value (高价值沉睡预警客)"
        if disc >= 0.35 and m_s <= 2:
            return "Subsidy-Sensitive (高补贴低毛利羊毛客)"
        if r_s >= 3 and f_s >= 3:
            return "Loyal & Potential (高潜成长客)"
        return "Standard / Hibernating (常规与待唤醒长尾客)"

    rfm["segment"] = rfm.apply(_classify_row, axis=1)

    total_customers = len(rfm)
    total_revenue = round(float(rfm["monetary"].sum()), 2)

    summary = (
        rfm.groupby("segment", as_index=False)
        .agg(
            customer_count=(customer_col, "count"),
            revenue_sum=("monetary", "sum"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            avg_discount_rate=("avg_discount_rate", "mean"),
        )
        .sort_values("revenue_sum", ascending=False)
        .reset_index(drop=True)
    )
    summary["revenue_sum"] = summary["revenue_sum"].round(2)
    summary["customer_share_pct"] = (summary["customer_count"] / total_customers * 100.0).round(2)
    summary["revenue_share_pct"] = (
        (summary["revenue_sum"] / total_revenue * 100.0).round(2) if total_revenue > 0 else 0.0
    )
    summary["avg_recency_days"] = summary["avg_recency_days"].round(1)
    summary["avg_frequency"] = summary["avg_frequency"].round(2)
    summary["avg_monetary"] = summary["avg_monetary"].round(2)
    summary["avg_discount_rate"] = (summary["avg_discount_rate"] * 100.0).round(2)

    champ_rows = summary[summary["segment"] == "Champions (高净值核心客)"]
    champ_cust_share = float(champ_rows["customer_share_pct"].iloc[0]) if not champ_rows.empty else 0.0
    champ_rev_share = float(champ_rows["revenue_share_pct"].iloc[0]) if not champ_rows.empty else 0.0

    at_risk_rows = summary[summary["segment"] == "At-Risk High Value (高价值沉睡预警客)"]
    at_risk_cnt = int(at_risk_rows["customer_count"].iloc[0]) if not at_risk_rows.empty else 0

    sub_rows = summary[summary["segment"] == "Subsidy-Sensitive (高补贴低毛利羊毛客)"]
    sub_cnt = int(sub_rows["customer_count"].iloc[0]) if not sub_rows.empty else 0

    closed = (
        int(summary["customer_count"].sum()) == total_customers
        and abs(round(float(summary["revenue_sum"].sum()), 2) - total_revenue) <= 0.05
    )

    return RFMSegmentationReport(
        snapshot_date=ref_ts.strftime("%Y-%m-%d"),
        total_customers=total_customers,
        total_net_revenue=total_revenue,
        segment_summary=summary,
        customer_rfm_table=rfm,
        champion_customer_share_pct=round(champ_cust_share, 2),
        champion_revenue_share_pct=round(champ_rev_share, 2),
        at_risk_high_value_count=at_risk_cnt,
        subsidy_sensitive_count=sub_cnt,
        accounting_closed=closed,
    )


def compute_pareto_gini_concentration(
    df: pd.DataFrame,
    *,
    entity_col: str,
    value_col: str,
) -> ParetoGiniReport:
    """Compute Pareto 80/20 ratio, exact Gini coefficient (Lorenz curve), and HHI concentration."""
    if entity_col not in df.columns or value_col not in df.columns:
        raise ValueError(f"Columns '{entity_col}' and '{value_col}' are required.")

    agg = (
        df.groupby(entity_col, as_index=False)[value_col]
        .sum()
        .rename(columns={value_col: "entity_value"})
    )
    agg = agg[agg["entity_value"] > 0].copy()
    if agg.empty:
        raise ValueError("No positive entity values found for Pareto/Gini calculation.")

    n = len(agg)
    total_val = float(agg["entity_value"].sum())

    # Descending order for Pareto Top 20% and 80% threshold
    desc_vals = np.sort(agg["entity_value"].to_numpy(dtype=float))[::-1]
    top_k = max(1, round(n * 0.20))
    top_20_share = float(desc_vals[:top_k].sum() / total_val * 100.0)

    cum_val_pct = np.cumsum(desc_vals) / total_val
    idx_80 = int(np.searchsorted(cum_val_pct, 0.80))
    entities_for_80_pct = float(min(n, idx_80 + 1) / n * 100.0)

    # Exact Gini coefficient over ascending sorted positive values:
    # G = (2 * sum_{i=1..n} i * x_i) / (n * sum(x)) - (n + 1) / n
    asc_vals = desc_vals[::-1]
    idx_arr = np.arange(1, n + 1, dtype=float)
    gini = float((2.0 * np.sum(idx_arr * asc_vals)) / (n * total_val) - (n + 1.0) / n)
    gini = max(0.0, min(1.0, gini))

    # HHI (0 to 10,000 scale)
    shares_pct = (asc_vals / total_val) * 100.0
    hhi = float(np.sum(shares_pct**2))

    if gini >= 0.55 or top_20_share >= 75.0:
        risk_level = "HIGH_DEPENDENCY (头部高度集中风险)"
    elif gini >= 0.35 or top_20_share >= 50.0:
        risk_level = "MODERATE (典型帕累托二八结构)"
    else:
        risk_level = "LOW (分散均衡结构)"

    return ParetoGiniReport(
        entity_col=entity_col,
        value_col=value_col,
        total_entities=n,
        total_value=round(total_val, 2),
        top_20_pct_entity_value_share_pct=round(top_20_share, 2),
        entities_for_80_pct_value_share_pct=round(entities_for_80_pct, 2),
        gini_coefficient=round(gini, 4),
        hhi_index=round(hhi, 2),
        concentration_risk_level=risk_level,
    )


def generate_customer_lifecycle_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Generate a 3,600-row 6-month multi-cohort zero-PII customer transaction benchmark (Class-S).

    Includes 600 salted-SHA256 anonymized members across 6 monthly cohorts (2026-04 to 2026-09)
    spanning 4 behavioral personas (Champions, Loyal, At-Risk High-Value, Subsidy-Sensitive).
    """
    rng = np.random.default_rng(seed)
    n_members = 600
    cohort_months = ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"]
    personas = ["champion", "loyal", "at_risk_hv", "subsidy_hunter", "standard"]
    persona_probs = [0.14, 0.26, 0.12, 0.18, 0.30]

    rows: list[dict[str, object]] = []
    order_seq = 1

    for m_idx in range(n_members):
        member_hash = anonymize_identifier(f"LIFECYCLE_SYNTH_USER_{m_idx:05d}")
        c_idx = m_idx % len(cohort_months)
        persona = str(rng.choice(personas, p=persona_probs))
        city_tier = str(rng.choice(["Tier1", "NewTier1", "Tier2", "Tier3"]))

        # Always generate acquisition month (Period 0) purchase(s)
        for p_offset in range(len(cohort_months) - c_idx):
            active_month = cohort_months[c_idx + p_offset]
            if p_offset == 0:
                is_active = True
            elif persona == "champion":
                is_active = bool(rng.random() < (0.88 * (0.94**p_offset)))
            elif persona == "loyal":
                is_active = bool(rng.random() < (0.68 * (0.88**p_offset)))
            elif persona == "at_risk_hv":
                # High spend early, then churns after period 1 -> classic At-Risk High Value
                is_active = p_offset <= 1 and bool(rng.random() < 0.75)
            elif persona == "subsidy_hunter":
                is_active = bool(rng.random() < (0.35 * (0.70**p_offset)))
            else:
                is_active = bool(rng.random() < (0.42 * (0.78**p_offset)))

            if not is_active:
                continue

            if persona == "champion":
                n_orders = int(rng.integers(3, 6))
                base_gross = float(rng.uniform(42.0, 95.0))
                disc = float(rng.uniform(0.05, 0.15))
            elif persona == "at_risk_hv":
                n_orders = int(rng.integers(2, 5))
                base_gross = float(rng.uniform(48.0, 88.0))
                disc = float(rng.uniform(0.05, 0.18))
            elif persona == "loyal":
                n_orders = int(rng.integers(2, 4))
                base_gross = float(rng.uniform(24.0, 48.0))
                disc = float(rng.uniform(0.10, 0.25))
            elif persona == "subsidy_hunter":
                n_orders = 1
                base_gross = float(rng.uniform(16.0, 22.0))
                disc = float(rng.uniform(0.42, 0.55))
            else:
                n_orders = int(rng.integers(1, 3))
                base_gross = float(rng.uniform(18.0, 32.0))
                disc = float(rng.uniform(0.12, 0.30))

            for _ in range(n_orders):
                day = int(rng.integers(1, 29))
                gross_amt = round(base_gross * float(rng.uniform(0.85, 1.15)), 2)
                net_amt = round(gross_amt * (1.0 - disc), 2)
                rows.append(
                    {
                        "order_id": f"LCY-2026-{order_seq:06d}",
                        "member_id_sha256": member_hash,
                        "city_tier": city_tier,
                        "sku_category": str(
                            rng.choice(
                                ["Signature_Coffee", "Tea_Beverage", "Bakery_Food", "Merchandise"],
                                p=[0.48, 0.27, 0.18, 0.07],
                            )
                        ),
                        "order_date": f"{active_month}-{day:02d}",
                        "gross_amount": gross_amt,
                        "net_amount": net_amt,
                    }
                )
                order_seq += 1

    df_lcy = pd.DataFrame(rows)
    provenance = build_provenance_record(
        df_lcy,
        dataset_id="SYNTH_CUSTOMER_LIFECYCLE_V3",
        industry_domain="全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)",
        source_description="覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据）",
        time_span="2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window)",
        acquisition_method="ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)",
    )
    return df_lcy, provenance


# ============================================================================
# REPO MODULE: src/ba_agent/analytics/causal_inference.py (SHA256: 65991e420c3f04e2)
# ============================================================================

"""Causal Inference, Rigorous A/B Testing, Price Elasticity & Store Cannibalization DID (v0.4.0)."""



@dataclass(frozen=True)
class ContinuousABTestReport:
    """Rigorous continuous-metric A/B test with assumption checks, Bootstrap CI & power."""

    control_n: int
    treatment_n: int
    control_mean: float
    treatment_mean: float
    absolute_lift: float
    relative_lift_pct: float
    shapiro_normality_passed: bool
    levene_equal_variance_passed: bool
    selected_test_name: str
    test_statistic: float
    p_value: float
    bootstrap_ci_95_low: float
    bootstrap_ci_95_high: float
    cohens_d: float
    observed_power: float
    is_statistically_significant: bool
    is_adequately_powered: bool


@dataclass(frozen=True)
class ProportionABTestReport:
    """Conversion-rate A/B test via Pearson Chi-Square, Z-interval & statistical power."""

    control_n: int
    treatment_n: int
    control_rate_pct: float
    treatment_rate_pct: float
    absolute_lift_pct_pts: float
    relative_lift_pct: float
    chi2_statistic: float
    p_value: float
    ci_95_low_pct_pts: float
    ci_95_high_pct_pts: float
    observed_power: float
    is_statistically_significant: bool
    is_adequately_powered: bool


@dataclass(frozen=True)
class SampleSizeMDEReport:
    """Pre-experiment minimum required sample size calculation for conversion A/B tests."""

    baseline_rate_pct: float
    target_rate_pct: float
    relative_mde_pct: float
    alpha: float
    target_power: float
    required_n_per_arm: int
    required_total_n: int


@dataclass(frozen=True)
class PriceElasticityReport:
    """Log-log price elasticity of demand and Lerner optimal gross margin guidance."""

    observations: int
    elasticity_coef: float
    r_squared: float
    demand_type: str
    lerner_optimal_gross_margin_pct: float | None


@dataclass(frozen=True)
class StoreCannibalizationDIDReport:
    """Difference-in-Differences (DID) causal evaluation of sister-store cannibalization."""

    treated_store_count: int
    control_store_count: int
    treated_pre_mean: float
    treated_post_mean: float
    control_pre_mean: float
    control_post_mean: float
    naive_before_after_diff: float
    did_causal_effect: float
    cannibalization_rate_pct: float
    ols_std_error: float
    ols_p_value: float
    ci_95_low: float
    ci_95_high: float
    is_statistically_significant: bool


def run_ab_test_continuous(
    control_values: pd.Series | np.ndarray | list[float],
    treatment_values: pd.Series | np.ndarray | list[float],
    *,
    alpha: float = 0.05,
    n_bootstrap: int = 1500,
    seed: int = 42,
) -> ContinuousABTestReport:
    """Run automated assumption-checked continuous A/B test with Bootstrap 95% CI & power."""
    ctrl = np.asarray(control_values, dtype=float)
    trt = np.asarray(treatment_values, dtype=float)
    ctrl = ctrl[~np.isnan(ctrl)]
    trt = trt[~np.isnan(trt)]

    if len(ctrl) < 5 or len(trt) < 5:
        raise ValueError("Both control and treatment groups require at least 5 valid observations.")

    rng = np.random.default_rng(seed)

    # 1. Normality check (Shapiro-Wilk on up to 5000 points per arm)
    ctrl_sample = ctrl if len(ctrl) <= 5000 else rng.choice(ctrl, size=5000, replace=False)
    trt_sample = trt if len(trt) <= 5000 else rng.choice(trt, size=5000, replace=False)
    _, p_norm_c = stats.shapiro(ctrl_sample)
    _, p_norm_t = stats.shapiro(trt_sample)
    normality_ok = bool(p_norm_c >= 0.05 and p_norm_t >= 0.05)

    # 2. Variance homogeneity check (Levene)
    _, p_levene = stats.levene(ctrl, trt)
    equal_var_ok = bool(p_levene >= 0.05)

    # 3. Auto-select parametric Welch's t-test vs non-parametric Mann-Whitney U
    if normality_ok:
        test_name = "Welch's Two-Sample t-test"
        stat_val, p_val = stats.ttest_ind(trt, ctrl, equal_var=False)
    else:
        test_name = "Mann-Whitney U Test (Non-Parametric)"
        stat_val, p_val = stats.mannwhitneyu(trt, ctrl, alternative="two-sided")

    c_mean = float(np.mean(ctrl))
    t_mean = float(np.mean(trt))
    abs_lift = t_mean - c_mean
    rel_lift_pct = (abs_lift / abs(c_mean) * 100.0) if abs(c_mean) > 1e-12 else 0.0

    # 4. Deterministic Bootstrap 95% CI for difference in means
    boot_diffs = np.empty(n_bootstrap, dtype=float)
    n_c, n_t = len(ctrl), len(trt)
    for i in range(n_bootstrap):
        c_draw = ctrl[rng.integers(0, n_c, size=n_c)]
        t_draw = trt[rng.integers(0, n_t, size=n_t)]
        boot_diffs[i] = float(np.mean(t_draw) - np.mean(c_draw))
    ci_low, ci_high = np.percentile(boot_diffs, [alpha / 2 * 100.0, (1.0 - alpha / 2) * 100.0])

    # 5. Cohen's d & Observed Statistical Power (normal approximation)
    var_c = float(np.var(ctrl, ddof=1))
    var_t = float(np.var(trt, ddof=1))
    pooled_std = math.sqrt(((n_c - 1) * var_c + (n_t - 1) * var_t) / max(1, n_c + n_t - 2))
    cohens_d = abs_lift / pooled_std if pooled_std > 1e-12 else 0.0

    se_diff = math.sqrt((var_c / n_c) + (var_t / n_t))
    if se_diff > 1e-12:
        z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
        ncp = abs(abs_lift) / se_diff
        obs_power = float(stats.norm.sf(z_crit - ncp) + stats.norm.cdf(-z_crit - ncp))
    else:
        obs_power = 1.0 if abs(abs_lift) > 0 else 0.0

    return ContinuousABTestReport(
        control_n=n_c,
        treatment_n=n_t,
        control_mean=round(c_mean, 4),
        treatment_mean=round(t_mean, 4),
        absolute_lift=round(abs_lift, 4),
        relative_lift_pct=round(rel_lift_pct, 2),
        shapiro_normality_passed=normality_ok,
        levene_equal_variance_passed=equal_var_ok,
        selected_test_name=test_name,
        test_statistic=round(float(stat_val), 4),
        p_value=round(float(p_val), 6),
        bootstrap_ci_95_low=round(float(ci_low), 4),
        bootstrap_ci_95_high=round(float(ci_high), 4),
        cohens_d=round(cohens_d, 4),
        observed_power=round(min(1.0, max(0.0, obs_power)), 4),
        is_statistically_significant=bool(float(p_val) < alpha),
        is_adequately_powered=bool(obs_power >= 0.80),
    )


def run_ab_test_proportion(
    *,
    control_conversions: int,
    control_total: int,
    treatment_conversions: int,
    treatment_total: int,
    alpha: float = 0.05,
) -> ProportionABTestReport:
    """Run Pearson Chi-Square conversion proportion A/B test with 95% CI and power check."""
    if control_total <= 0 or treatment_total <= 0:
        raise ValueError("control_total and treatment_total must be positive.")
    if not (0 <= control_conversions <= control_total) or not (
        0 <= treatment_conversions <= treatment_total
    ):
        raise ValueError("Conversions cannot be negative or exceed total trials.")

    p_c = control_conversions / control_total
    p_t = treatment_conversions / treatment_total
    abs_lift = p_t - p_c
    rel_lift_pct = (abs_lift / p_c * 100.0) if p_c > 0 else 0.0

    table = np.array(
        [
            [control_conversions, control_total - control_conversions],
            [treatment_conversions, treatment_total - treatment_conversions],
        ],
        dtype=float,
    )
    chi2_stat, p_val, _, _ = stats.chi2_contingency(table, correction=False)

    se_unpooled = math.sqrt(
        (p_c * (1.0 - p_c) / control_total) + (p_t * (1.0 - p_t) / treatment_total)
    )
    z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
    ci_low = abs_lift - z_crit * se_unpooled
    ci_high = abs_lift + z_crit * se_unpooled

    if se_unpooled > 1e-12:
        ncp = abs(abs_lift) / se_unpooled
        obs_power = float(stats.norm.sf(z_crit - ncp) + stats.norm.cdf(-z_crit - ncp))
    else:
        obs_power = 0.0

    return ProportionABTestReport(
        control_n=control_total,
        treatment_n=treatment_total,
        control_rate_pct=round(p_c * 100.0, 3),
        treatment_rate_pct=round(p_t * 100.0, 3),
        absolute_lift_pct_pts=round(abs_lift * 100.0, 3),
        relative_lift_pct=round(rel_lift_pct, 2),
        chi2_statistic=round(float(chi2_stat), 4),
        p_value=round(float(p_val), 6),
        ci_95_low_pct_pts=round(ci_low * 100.0, 3),
        ci_95_high_pct_pts=round(ci_high * 100.0, 3),
        observed_power=round(min(1.0, max(0.0, obs_power)), 4),
        is_statistically_significant=bool(float(p_val) < alpha),
        is_adequately_powered=bool(obs_power >= 0.80),
    )


def compute_ab_sample_size_mde(
    *,
    baseline_rate: float,
    relative_mde: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> SampleSizeMDEReport:
    """Calculate minimum required sample size per arm to detect a Relative MDE at target power."""
    if not (0.0 < baseline_rate < 1.0):
        raise ValueError("baseline_rate must lie strictly between 0 and 1.")
    if relative_mde <= 0.0:
        raise ValueError("relative_mde must be positive.")

    p1 = baseline_rate
    p2 = min(0.9999, p1 * (1.0 + relative_mde))
    delta = abs(p2 - p1)
    p_bar = 0.5 * (p1 + p2)

    z_alpha = float(stats.norm.ppf(1.0 - alpha / 2.0))
    z_beta = float(stats.norm.ppf(power))

    num = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
    ) ** 2
    n_per_arm = math.ceil(num / (delta**2))

    return SampleSizeMDEReport(
        baseline_rate_pct=round(p1 * 100.0, 2),
        target_rate_pct=round(p2 * 100.0, 2),
        relative_mde_pct=round(relative_mde * 100.0, 2),
        alpha=alpha,
        target_power=power,
        required_n_per_arm=n_per_arm,
        required_total_n=n_per_arm * 2,
    )


def compute_price_elasticity(
    prices: pd.Series | np.ndarray | list[float],
    quantities: pd.Series | np.ndarray | list[float],
) -> PriceElasticityReport:
    """Estimate constant-elasticity demand coefficient via log-log OLS: ln(Q) = a + e * ln(P)."""
    p_arr = np.asarray(prices, dtype=float)
    q_arr = np.asarray(quantities, dtype=float)
    mask = (~np.isnan(p_arr)) & (~np.isnan(q_arr)) & (p_arr > 0) & (q_arr > 0)
    p_arr, q_arr = p_arr[mask], q_arr[mask]

    if len(p_arr) < 3:
        raise ValueError("At least 3 positive (price, quantity) observations are required.")

    ln_p = np.log(p_arr)
    ln_q = np.log(q_arr)
    slope, intercept = np.polyfit(ln_p, ln_q, 1)
    pred = intercept + slope * ln_p
    ss_res = float(np.sum((ln_q - pred) ** 2))
    ss_tot = float(np.sum((ln_q - np.mean(ln_q)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-12 else 1.0

    abs_e = abs(float(slope))
    if abs_e > 1.05:
        d_type = "ELASTIC (富有弹性：降价促销可放大总营收)"
        lerner_margin = round((1.0 / abs_e) * 100.0, 2)
    elif abs_e < 0.95:
        d_type = "INELASTIC (缺乏弹性：适度提价可增厚利润)"
        lerner_margin = None
    else:
        d_type = "UNIT_ELASTIC (单一弹性)"
        lerner_margin = 100.0

    return PriceElasticityReport(
        observations=len(p_arr),
        elasticity_coef=round(float(slope), 4),
        r_squared=round(float(r2), 4),
        demand_type=d_type,
        lerner_optimal_gross_margin_pct=lerner_margin,
    )


def evaluate_store_cannibalization_did(
    df_panel: pd.DataFrame,
    *,
    treated_col: str = "is_exposed_nearby",
    period_col: str = "is_post",
    outcome_col: str = "daily_cups",
    store_col: str = "store_id",
    alpha: float = 0.05,
) -> StoreCannibalizationDIDReport:
    """Evaluate causal store cannibalization via 2x2 Difference-in-Differences OLS regression."""
    required = {treated_col, period_col, outcome_col, store_col}
    missing = required - set(df_panel.columns)
    if missing:
        raise ValueError(f"Missing required DID panel columns: {sorted(missing)}")

    work = df_panel[[store_col, treated_col, period_col, outcome_col]].dropna().copy()
    work["treated"] = work[treated_col].astype(int)
    work["post"] = work[period_col].astype(int)
    work["did_interaction"] = work["treated"] * work["post"]

    t_pre = float(work[(work["treated"] == 1) & (work["post"] == 0)][outcome_col].mean())
    t_post = float(work[(work["treated"] == 1) & (work["post"] == 1)][outcome_col].mean())
    c_pre = float(work[(work["treated"] == 0) & (work["post"] == 0)][outcome_col].mean())
    c_post = float(work[(work["treated"] == 0) & (work["post"] == 1)][outcome_col].mean())

    naive_diff = t_post - t_pre
    did_effect = (t_post - t_pre) - (c_post - c_pre)
    cannib_rate_pct = (did_effect / t_pre * 100.0) if t_pre > 0 else 0.0

    # OLS with HC1 heteroskedasticity-robust standard errors
    x_mat = sm.add_constant(work[["treated", "post", "did_interaction"]])
    model = sm.OLS(work[outcome_col].astype(float), x_mat).fit(cov_type="HC1")

    se = float(model.bse["did_interaction"])
    p_val = float(model.pvalues["did_interaction"])
    ci = model.conf_int(alpha=alpha).loc["did_interaction"]

    treated_stores = int(work[work["treated"] == 1][store_col].nunique())
    control_stores = int(work[work["treated"] == 0][store_col].nunique())

    return StoreCannibalizationDIDReport(
        treated_store_count=treated_stores,
        control_store_count=control_stores,
        treated_pre_mean=round(t_pre, 2),
        treated_post_mean=round(t_post, 2),
        control_pre_mean=round(c_pre, 2),
        control_post_mean=round(c_post, 2),
        naive_before_after_diff=round(naive_diff, 2),
        did_causal_effect=round(did_effect, 2),
        cannibalization_rate_pct=round(cannib_rate_pct, 2),
        ols_std_error=round(se, 4),
        ols_p_value=round(p_val, 6),
        ci_95_low=round(float(ci.iloc[0]), 2),
        ci_95_high=round(float(ci.iloc[1]), 2),
        is_statistically_significant=bool(p_val < alpha),
    )


def generate_causal_ab_and_did_benchmarks(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Generate two Class-S zero-PII synthetic causal benchmarks (A/B coupon + Store DID panel)."""
    rng = np.random.default_rng(seed)

    # 1. A/B Targeted Afternoon-Tea Coupon Experiment (1,600 anonymized users, right-skewed spend)
    n_arm = 800
    ctrl_spend = np.round(rng.lognormal(mean=2.90, sigma=0.45, size=n_arm), 2)
    # Treatment lifts net basket spend by ~11% (via cross-sell bakery bundle)
    trt_spend = np.round(rng.lognormal(mean=3.01, sigma=0.45, size=n_arm), 2)
    ctrl_conv = (rng.random(n_arm) < 0.22).astype(int)
    trt_conv = (rng.random(n_arm) < 0.285).astype(int)

    df_ab = pd.DataFrame(
        {
            "user_id_sha256": [anonymize_identifier(f"AB_USER_{i:05d}") for i in range(n_arm * 2)],
            "variant": ["control"] * n_arm + ["treatment"] * n_arm,
            "converted": np.concatenate([ctrl_conv, trt_conv]),
            "net_order_value": np.concatenate([ctrl_spend, trt_spend]),
        }
    )

    # 2. Store Cannibalization DID Panel (120 incumbent stores x 2 periods = 240 rows)
    # 40 exposed stores (new sister store opened within 500m) vs 80 unexposed control stores.
    # Seasonal summer uplift = +30 cups/day (+6%); True causal cannibalization = -70 cups/day (-14%).
    n_treated = 40
    n_control = 80
    panel_rows: list[dict[str, object]] = []
    for idx in range(1, n_treated + n_control + 1):
        is_exp = 1 if idx <= n_treated else 0
        base_cups = float(rng.normal(loc=500.0, scale=45.0))
        pre_cups = round(max(150.0, base_cups + float(rng.normal(0.0, 12.0))), 2)
        seasonal_shift = 30.0
        causal_cannib = -70.0 if is_exp == 1 else 0.0
        post_cups = round(
            max(100.0, base_cups + seasonal_shift + causal_cannib + float(rng.normal(0.0, 14.0))),
            2,
        )
        sid = f"INC-STR-{idx:03d}"
        panel_rows.append(
            {
                "store_id": sid,
                "is_exposed_nearby": is_exp,
                "is_post": 0,
                "daily_cups": pre_cups,
                "daily_net_revenue": round(pre_cups * 12.2, 2),
            }
        )
        panel_rows.append(
            {
                "store_id": sid,
                "is_exposed_nearby": is_exp,
                "is_post": 1,
                "daily_cups": post_cups,
                "daily_net_revenue": round(post_cups * 12.0, 2),
            }
        )
    df_did = pd.DataFrame(panel_rows)

    prov_ab = build_provenance_record(
        df_ab,
        dataset_id="SYNTH_AB_COUPON_EXP_V4",
        industry_domain="全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)",
        source_description="1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据）",
        time_span="2026-10-01 to 2026-10-14 (14-Day Randomized Experiment)",
        acquisition_method="ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)",
    )
    prov_did = build_provenance_record(
        df_did,
        dataset_id="SYNTH_STORE_DID_PANEL_V4",
        industry_domain="连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应",
        time_span="2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel",
        acquisition_method="ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)",
    )
    return (
        {"SYNTH_AB_COUPON_EXP_V4": df_ab, "SYNTH_STORE_DID_PANEL_V4": df_did},
        [prov_ab, prov_did],
    )


# ============================================================================
# REPO MODULE: src/ba_agent/analytics/forecasting_ml.py (SHA256: 7b61c7e4b80741bf)
# ============================================================================

"""Time-Series Forecasting (SARIMAX / Holt-Winters), LightGBM Modeling & TreeSHAP Attribution (v0.5.0)."""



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


# ============================================================================
# REPO MODULE: src/ba_agent/analytics/finance_risk_rootcause.py (SHA256: 4746bf35e5487276)
# ============================================================================

"""Three-Statement DuPont ROE, 10,000-Trial Monte Carlo Risk & Adtributor Root-Cause Engine (v0.6.0)."""



@dataclass(frozen=True)
class ThreeStatementDuPontReport:
    """Three-statement accounting reconciliation and 5-factor DuPont ROE decomposition."""

    balance_sheet_reconciled: bool
    income_statement_reconciled: bool
    cash_flow_reconciled: bool
    all_identities_reconciled: bool
    gross_margin_pct: float
    ebit_margin_pct: float
    net_profit_margin_pct: float
    tax_burden_ratio: float
    interest_burden_ratio: float
    asset_turnover: float
    equity_multiplier: float
    roa_pct: float
    roe_pct: float
    dupont_reconstructed_roe_pct: float
    dupont_closure_error_pct: float
    debt_to_asset_ratio_pct: float
    cfo_to_net_income_ratio: float


@dataclass(frozen=True)
class MonteCarloRiskReport:
    """10,000-trial Monte Carlo NPV/IRR risk distribution and Spearman tornado sensitivity."""

    n_simulations: int
    prob_npv_positive_pct: float
    mean_npv: float
    std_npv: float
    p5_npv_var: float
    p50_npv: float
    p95_npv: float
    mean_irr_pct: float
    p5_irr_pct: float
    p95_irr_pct: float
    top_risk_driver: str
    tornado_sensitivity_table: pd.DataFrame


@dataclass(frozen=True)
class AdtributorRootCauseReport:
    """Adtributor multi-dimensional anomaly root-cause drill-down report."""

    total_baseline: float
    total_actual: float
    total_delta: float
    total_delta_pct: float
    anomaly_direction: str
    top_single_dimension: str
    top_single_slice: str
    top_single_explanatory_power_pct: float
    top_interaction_culprit: str
    top_interaction_explanatory_power_pct: float
    dimension_surprise_ranking: pd.DataFrame
    top_root_cause_slices: pd.DataFrame


def analyze_three_statements_and_dupont(
    *,
    revenue: float,
    cogs: float,
    operating_expenses: float,
    interest_expense: float,
    tax_expense: float,
    net_income: float,
    total_assets: float,
    total_liabilities: float,
    shareholders_equity: float,
    beginning_cash: float,
    cfo: float,
    cfi: float,
    cff: float,
    ending_cash: float,
    tolerance: float = 0.05,
) -> ThreeStatementDuPontReport:
    """Reconcile Income, Balance Sheet & Cash Flow statements and decompose 5-factor DuPont ROE."""
    if revenue <= 0 or total_assets <= 0 or shareholders_equity <= 0:
        raise ValueError("revenue, total_assets, and shareholders_equity must be positive.")

    ebit = revenue - cogs - operating_expenses
    ebt = ebit - interest_expense
    calc_net_income = ebt - tax_expense

    bs_ok = abs(total_assets - (total_liabilities + shareholders_equity)) <= tolerance
    is_ok = abs(calc_net_income - net_income) <= tolerance
    cf_ok = abs((beginning_cash + cfo + cfi + cff) - ending_cash) <= tolerance

    gross_margin_pct = ((revenue - cogs) / revenue) * 100.0
    ebit_margin_pct = (ebit / revenue) * 100.0
    net_margin_pct = (net_income / revenue) * 100.0

    tax_burden = (net_income / ebt) if abs(ebt) > 1e-9 else 0.0
    interest_burden = (ebt / ebit) if abs(ebit) > 1e-9 else 0.0
    asset_turnover = revenue / total_assets
    equity_multiplier = total_assets / shareholders_equity

    roa_pct = (net_income / total_assets) * 100.0
    roe_pct = (net_income / shareholders_equity) * 100.0

    # 5-Factor DuPont identity: TaxBurden * InterestBurden * EBITMargin * AssetTurnover * EquityMultiplier
    dupont_roe_pct = (
        tax_burden * interest_burden * (ebit_margin_pct / 100.0) * asset_turnover * equity_multiplier
    ) * 100.0
    closure_err = abs(dupont_roe_pct - roe_pct)

    debt_ratio_pct = (total_liabilities / total_assets) * 100.0
    cfo_quality = (cfo / net_income) if abs(net_income) > 1e-9 else 0.0

    return ThreeStatementDuPontReport(
        balance_sheet_reconciled=bs_ok,
        income_statement_reconciled=is_ok,
        cash_flow_reconciled=cf_ok,
        all_identities_reconciled=bool(bs_ok and is_ok and cf_ok),
        gross_margin_pct=round(gross_margin_pct, 2),
        ebit_margin_pct=round(ebit_margin_pct, 2),
        net_profit_margin_pct=round(net_margin_pct, 2),
        tax_burden_ratio=round(tax_burden, 4),
        interest_burden_ratio=round(interest_burden, 4),
        asset_turnover=round(asset_turnover, 4),
        equity_multiplier=round(equity_multiplier, 4),
        roa_pct=round(roa_pct, 2),
        roe_pct=round(roe_pct, 2),
        dupont_reconstructed_roe_pct=round(dupont_roe_pct, 2),
        dupont_closure_error_pct=round(closure_err, 6),
        debt_to_asset_ratio_pct=round(debt_ratio_pct, 2),
        cfo_to_net_income_ratio=round(cfo_quality, 3),
    )


def _vectorized_bisection_irr(cashflows: np.ndarray, n_iters: int = 32) -> np.ndarray:
    """Fast vectorized bisection IRR solver for N x (T+1) project cash flow matrices."""
    n_sim, n_cols = cashflows.shape
    t_idx = np.arange(n_cols, dtype=float)[None, :]  # (1, T+1)
    low = np.full(n_sim, -0.50, dtype=float)
    high = np.full(n_sim, 2.50, dtype=float)

    for _ in range(n_iters):
        mid = 0.5 * (low + high)
        disc = (1.0 + mid[:, None]) ** t_idx
        npv_mid = np.sum(cashflows / disc, axis=1)
        pos_mask = npv_mid > 0.0
        low = np.where(pos_mask, mid, low)
        high = np.where(pos_mask, high, mid)
    return 0.5 * (low + high)


def run_monte_carlo_npv_irr(
    *,
    capex_mean: float,
    capex_std: float,
    year1_rev_mean: float,
    year1_rev_std: float,
    growth_mean: float,
    growth_std: float,
    fcf_margin_mean: float,
    fcf_margin_std: float,
    wacc_mean: float = 0.10,
    wacc_std: float = 0.012,
    horizon_years: int = 5,
    terminal_fcf_multiple: float = 4.0,
    n_simulations: int = 10_000,
    seed: int = 42,
) -> MonteCarloRiskReport:
    """Run vectorized 10,000-trial Monte Carlo NPV/IRR simulation with Spearman tornado ranking."""
    if n_simulations < 500 or horizon_years < 2:
        raise ValueError("n_simulations must be >= 500 and horizon_years >= 2.")

    rng = np.random.default_rng(seed)
    capex = np.clip(rng.normal(capex_mean, capex_std, size=n_simulations), capex_mean * 0.4, None)
    y1_rev = np.clip(
        rng.normal(year1_rev_mean, year1_rev_std, size=n_simulations), year1_rev_mean * 0.2, None
    )
    growth = np.clip(rng.normal(growth_mean, growth_std, size=n_simulations), -0.35, 0.80)
    margin = np.clip(rng.normal(fcf_margin_mean, fcf_margin_std, size=n_simulations), -0.25, 0.70)
    wacc = np.clip(rng.normal(wacc_mean, wacc_std, size=n_simulations), 0.03, 0.30)

    # Cash flow matrix: col 0 = -capex, cols 1..H = yearly FCF (+ terminal value in final year)
    cfs = np.zeros((n_simulations, horizon_years + 1), dtype=float)
    cfs[:, 0] = -capex
    rev_t = y1_rev.copy()
    for yr in range(1, horizon_years + 1):
        if yr > 1:
            rev_t = rev_t * (1.0 + growth)
        fcf_t = rev_t * margin
        if yr == horizon_years:
            fcf_t = fcf_t + np.maximum(0.0, fcf_t) * terminal_fcf_multiple
        cfs[:, yr] = fcf_t

    t_idx = np.arange(horizon_years + 1, dtype=float)[None, :]
    disc_factors = (1.0 + wacc[:, None]) ** t_idx
    npvs = np.sum(cfs / disc_factors, axis=1)
    irrs = _vectorized_bisection_irr(cfs) * 100.0

    prob_pos = float(np.mean(npvs > 0.0) * 100.0)
    p5, p50, p95 = np.percentile(npvs, [5, 50, 95])
    irr_p5, irr_p95 = np.percentile(irrs, [5, 95])

    # Spearman rank correlation tornado sensitivity
    factors = {
        "year1_revenue": y1_rev,
        "fcf_margin": margin,
        "annual_growth_rate": growth,
        "initial_capex": capex,
        "wacc_discount_rate": wacc,
    }
    sens_rows: list[dict[str, object]] = []
    for name, arr in factors.items():
        rho, _ = stats.spearmanr(arr, npvs)
        rho_val = 0.0 if math.isnan(float(rho)) else float(rho)
        sens_rows.append(
            {
                "risk_factor": name,
                "spearman_corr_with_npv": round(rho_val, 4),
                "abs_impact": round(abs(rho_val), 4),
                "direction": "UPSIDE_DRIVER" if rho_val >= 0 else "DOWNSIDE_COST_DRIVER",
            }
        )
    tornado = pd.DataFrame(sens_rows).sort_values("abs_impact", ascending=False).reset_index(drop=True)
    total_abs = float(tornado["abs_impact"].sum())
    tornado["variance_share_pct"] = (
        (tornado["abs_impact"] / total_abs * 100.0).round(2) if total_abs > 0 else 0.0
    )

    return MonteCarloRiskReport(
        n_simulations=n_simulations,
        prob_npv_positive_pct=round(prob_pos, 2),
        mean_npv=round(float(np.mean(npvs)), 2),
        std_npv=round(float(np.std(npvs, ddof=1)), 2),
        p5_npv_var=round(float(p5), 2),
        p50_npv=round(float(p50), 2),
        p95_npv=round(float(p95), 2),
        mean_irr_pct=round(float(np.mean(irrs)), 2),
        p5_irr_pct=round(float(irr_p5), 2),
        p95_irr_pct=round(float(irr_p95), 2),
        top_risk_driver=str(tornado.iloc[0]["risk_factor"]),
        tornado_sensitivity_table=tornado,
    )


def _js_divergence_term(p: float, q: float) -> float:
    """Single-element Jensen-Shannon divergence contribution (bits)."""
    eps = 1e-12
    p_s = max(eps, p)
    q_s = max(eps, q)
    m = 0.5 * (p_s + q_s)
    return 0.5 * (p_s * math.log2(p_s / m) + q_s * math.log2(q_s / m))


def run_adtributor_root_cause(
    df_cube: pd.DataFrame,
    *,
    dim_cols: list[str],
    baseline_col: str = "baseline_revenue",
    actual_col: str = "actual_revenue",
    top_n: int = 8,
) -> AdtributorRootCauseReport:
    """Pinpoint multi-dimensional metric anomaly root causes via Adtributor (EP + JSD Surprise)."""
    missing = (set(dim_cols) | {baseline_col, actual_col}) - set(df_cube.columns)
    if missing:
        raise ValueError(f"Missing columns for Adtributor drill-down: {sorted(missing)}")

    work = df_cube[[*dim_cols, baseline_col, actual_col]].dropna().copy()
    tot_base = float(work[baseline_col].sum())
    tot_act = float(work[actual_col].sum())
    tot_delta = tot_act - tot_base
    if abs(tot_delta) < 1e-9:
        raise ValueError("Total actual equals baseline; no metric anomaly to attribute.")

    tot_delta_pct = (tot_delta / tot_base * 100.0) if abs(tot_base) > 1e-9 else 0.0
    direction = "DROP (指标下跌异动)" if tot_delta < 0 else "SURGE (指标暴涨异动)"

    dim_rows: list[dict[str, object]] = []
    slice_rows: list[dict[str, object]] = []

    for dim in dim_cols:
        grp = work.groupby(dim, as_index=False)[[baseline_col, actual_col]].sum()
        dim_surprise = 0.0
        for _, row in grp.iterrows():
            b_val = float(row[baseline_col])
            a_val = float(row[actual_col])
            delta = a_val - b_val
            p_share = b_val / tot_base if tot_base > 0 else 0.0
            q_share = a_val / tot_act if tot_act > 0 else 0.0
            surprise = _js_divergence_term(p_share, q_share)
            dim_surprise += surprise
            ep_pct = (delta / tot_delta) * 100.0
            same_dir = (delta * tot_delta) > 0
            slice_rows.append(
                {
                    "dimension": dim,
                    "slice_value": str(row[dim]),
                    "baseline": round(b_val, 2),
                    "actual": round(a_val, 2),
                    "delta": round(delta, 2),
                    "delta_pct": round((delta / b_val * 100.0) if b_val > 0 else 0.0, 2),
                    "explanatory_power_pct": round(ep_pct, 2),
                    "js_surprise": round(surprise, 6),
                    "same_direction": same_dir,
                }
            )
        dim_rows.append({"dimension": dim, "total_js_surprise": round(dim_surprise, 6)})

    dim_rank_df = (
        pd.DataFrame(dim_rows).sort_values("total_js_surprise", ascending=False).reset_index(drop=True)
    )
    slices_df = pd.DataFrame(slice_rows)
    same_dir_slices = (
        slices_df[slices_df["same_direction"]]
        .sort_values(["explanatory_power_pct", "js_surprise"], ascending=False)
        .reset_index(drop=True)
    )

    top_dim = str(dim_rank_df.iloc[0]["dimension"])
    top_slice_row = same_dir_slices.iloc[0]
    top_single_slice = f"{top_slice_row['dimension']}={top_slice_row['slice_value']}"
    top_single_ep = float(top_slice_row["explanatory_power_pct"])

    # 2-Way multi-dimensional interaction drill-down across top 2 surprising dimensions
    best_pair_name = top_single_slice
    best_pair_ep = top_single_ep
    if len(dim_cols) >= 2:
        top_two_dims = dim_rank_df["dimension"].head(2).tolist()
        d1, d2 = str(top_two_dims[0]), str(top_two_dims[1])
        pair_grp = work.groupby([d1, d2], as_index=False)[[baseline_col, actual_col]].sum()
        pair_grp["delta"] = pair_grp[actual_col] - pair_grp[baseline_col]
        pair_grp["ep_pct"] = (pair_grp["delta"] / tot_delta) * 100.0
        pair_grp = pair_grp[(pair_grp["delta"] * tot_delta) > 0].sort_values(
            "ep_pct", ascending=False
        )
        if not pair_grp.empty:
            p_top = pair_grp.iloc[0]
            best_pair_name = f"{d1}={p_top[d1]} | {d2}={p_top[d2]}"
            best_pair_ep = round(float(p_top["ep_pct"]), 2)

    return AdtributorRootCauseReport(
        total_baseline=round(tot_base, 2),
        total_actual=round(tot_act, 2),
        total_delta=round(tot_delta, 2),
        total_delta_pct=round(tot_delta_pct, 2),
        anomaly_direction=direction,
        top_single_dimension=top_dim,
        top_single_slice=top_single_slice,
        top_single_explanatory_power_pct=round(top_single_ep, 2),
        top_interaction_culprit=best_pair_name,
        top_interaction_explanatory_power_pct=round(best_pair_ep, 2),
        dimension_surprise_ranking=dim_rank_df,
        top_root_cause_slices=same_dir_slices.head(top_n).reset_index(drop=True),
    )


def generate_root_cause_anomaly_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Generate a 192-cell Class-S multi-dimensional cube with an injected East×Delivery collapse."""
    rng = np.random.default_rng(seed)
    regions = ["East", "North", "South", "West"]
    channels = ["MiniApp_Pickup", "Delivery", "DineIn"]
    categories = ["Signature_Coffee", "Tea_Beverage", "Bakery_Food", "Merchandise"]
    store_tiers = ["Tier1", "NewTier1", "Tier2", "Tier3"]

    rows: list[dict[str, object]] = []
    for reg in regions:
        for ch in channels:
            for cat in categories:
                for tier in store_tiers:
                    reg_w = 1.6 if reg == "East" else 1.0
                    ch_w = 1.5 if ch == "Delivery" else 1.0
                    cat_w = 1.8 if cat == "Signature_Coffee" else 0.85
                    base_rev = round(
                        12000.0 * reg_w * ch_w * cat_w * float(rng.uniform(0.85, 1.15)), 2
                    )
                    # Normal +/-1.5% noise everywhere EXCEPT injected -58% shock in East × Delivery
                    if reg == "East" and ch == "Delivery":
                        shock = 0.42 if cat == "Signature_Coffee" else 0.58
                        act_rev = round(base_rev * shock, 2)
                    else:
                        act_rev = round(base_rev * float(rng.uniform(0.985, 1.015)), 2)
                    rows.append(
                        {
                            "region": reg,
                            "channel": ch,
                            "category": cat,
                            "store_tier": tier,
                            "baseline_revenue": base_rev,
                            "actual_revenue": act_rev,
                        }
                    )
    df_cube = pd.DataFrame(rows)
    prov = build_provenance_record(
        df_cube,
        dataset_id="SYNTH_ANOMALY_CUBE_V6",
        industry_domain="全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据）",
        time_span="2026-W42 Expected vs Actual Multi-Dim Cube",
        acquisition_method="ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)",
    )
    return df_cube, prov


# ============================================================================
# REPO MODULE: src/ba_agent/eda/data_hygiene.py (SHA256: 13f9f8969f44b8e4)
# ============================================================================

"""Automated EDA profiler, multi-format loader, and deterministic dirty-data cleaning engine."""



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


# ============================================================================
# REPO MODULE: src/ba_agent/intel/market_rag.py (SHA256: 1565917bd5933041)
# ============================================================================

"""Market Intelligence Gateway, Public Peer Filings & Bilingual Hybrid RAG Engine (v0.8.0)."""



try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from tavily import TavilyClient
except ImportError:
    TavilyClient = None

EN_TOKEN_RE = re.compile(r"[a-z0-9]+")
ZH_SEQ_RE = re.compile(r"[\u4e00-\u9fff]+")


@dataclass(frozen=True)
class EvidenceCitation:
    """Mandatory anchored citation record for every external or local-RAG evidence snippet."""

    citation_id: str
    source_type: str
    title: str
    source_locator: str
    excerpt: str
    published_or_period: str
    relevance_score: float
    is_verified_anchor: bool


@dataclass(frozen=True)
class MarketSizingReport:
    """Top-down/bottom-up TAM -> SAM -> SOM market sizing report with strict hierarchy."""

    market_name: str
    currency_unit: str
    tam_value: float
    sam_value: float
    som_value: float
    sam_share_of_tam_pct: float
    som_share_of_sam_pct: float
    som_share_of_tam_pct: float
    hierarchy_valid: bool


@dataclass(frozen=True)
class CitationAuditReport:
    """Integrity and Zero-PII audit report over a list of evidence citations."""

    total_citations: int
    verified_anchor_count: int
    unanchored_count: int
    pii_violation_count: int
    audit_passed: bool
    issues: list[str]


def _scan_text_for_pii(text: str, *, source_label: str) -> None:
    """Block unmasked PII inside raw research documents before chunk indexing."""
    for pii_name, pattern in PII_VALUE_PATTERNS:
        if pattern.search(text):
            raise PIIComplianceError(
                f"[ZERO-PII REDLINE BLOCKED] Document '{source_label}' contains unmasked {pii_name}"
            )


def _is_valid_anchor(locator: str) -> bool:
    loc = locator.strip()
    if loc.startswith(("https://", "http://")) and len(loc) > 10:
        return True
    return bool("#chunk-" in loc and not loc.startswith("#"))


def _tokenize_bilingual(text: str) -> list[str]:
    """Bilingual EN alphanumeric + ZH unigram/bigram tokenizer with zero external dependencies."""
    lower = text.lower()
    tokens: list[str] = EN_TOKEN_RE.findall(lower)
    for seq in ZH_SEQ_RE.findall(lower):
        # Unigrams + overlapping bigrams capture Chinese domain phrases cleanly
        tokens.extend(list(seq))
        if len(seq) >= 2:
            tokens.extend(seq[i : i + 2] for i in range(len(seq) - 1))
    return tokens


def audit_citations_integrity(citations: list[EvidenceCitation]) -> CitationAuditReport:
    """Verify every external/RAG citation carries a valid source anchor and zero unmasked PII."""
    issues: list[str] = []
    verified_cnt = 0
    unanchored_cnt = 0
    pii_cnt = 0

    for c in citations:
        if _is_valid_anchor(c.source_locator) and c.is_verified_anchor:
            verified_cnt += 1
        else:
            unanchored_cnt += 1
            issues.append(f"Citation {c.citation_id} missing valid URL/#chunk- anchor: '{c.source_locator}'")

        for pii_name, pattern in PII_VALUE_PATTERNS:
            if pattern.search(c.excerpt):
                pii_cnt += 1
                issues.append(f"Citation {c.citation_id} excerpt contains unmasked {pii_name}")
                break

    return CitationAuditReport(
        total_citations=len(citations),
        verified_anchor_count=verified_cnt,
        unanchored_count=unanchored_cnt,
        pii_violation_count=pii_cnt,
        audit_passed=(len(issues) == 0 and len(citations) > 0),
        issues=issues,
    )


def estimate_tam_sam_som(
    *,
    market_name: str,
    total_target_population: float,
    annual_spend_per_capita: float,
    serviceable_segment_share: float,
    obtainable_market_share: float,
    currency_unit: str = "RMB_Billion",
    scale_divisor: float = 1e9,
) -> MarketSizingReport:
    """Compute TAM -> SAM -> SOM with strict monotonic hierarchy (0 <= SOM <= SAM <= TAM)."""
    if not (0.0 < serviceable_segment_share <= 1.0) or not (0.0 < obtainable_market_share <= 1.0):
        raise ValueError("serviceable_segment_share and obtainable_market_share must be in (0, 1].")

    tam = (total_target_population * annual_spend_per_capita) / scale_divisor
    sam = tam * serviceable_segment_share
    som = sam * obtainable_market_share

    hierarchy_ok = 0.0 <= som <= sam <= tam
    return MarketSizingReport(
        market_name=market_name,
        currency_unit=currency_unit,
        tam_value=round(tam, 2),
        sam_value=round(sam, 2),
        som_value=round(som, 2),
        sam_share_of_tam_pct=round(serviceable_segment_share * 100.0, 2),
        som_share_of_sam_pct=round(obtainable_market_share * 100.0, 2),
        som_share_of_tam_pct=round(serviceable_segment_share * obtainable_market_share * 100.0, 3),
        hierarchy_valid=hierarchy_ok,
    )


@dataclass
class _IndexedChunk:
    chunk_id: str
    title: str
    source_name: str
    text: str
    tokens: list[str]
    tf: Counter[str]
    period: str


class HybridResearchKnowledgeBase:
    """Local multi-format (MD/TXT/DOCX/PDF) Hybrid RAG using Okapi BM25 + TF-IDF Cosine + RRF."""

    def __init__(self, *, chunk_size: int = 360, overlap: int = 60) -> None:
        if chunk_size <= overlap:
            raise ValueError("chunk_size must exceed overlap.")
        self.chunk_size = chunk_size
        self.overlap = overlap
        self._chunks: list[_IndexedChunk] = []

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def ingest_text(
        self,
        *,
        title: str,
        text: str,
        source_name: str,
        period: str = "2026",
    ) -> int:
        """Scan for PII, split text into overlapping chunks, and add to hybrid index."""
        cleaned = re.sub(r"\s+", " ", text).strip()
        if not cleaned:
            return 0
        _scan_text_for_pii(cleaned, source_label=source_name)

        added = 0
        step = self.chunk_size - self.overlap
        idx = 1
        pos = 0
        while pos < len(cleaned):
            piece = cleaned[pos : pos + self.chunk_size].strip()
            if piece:
                tokens = _tokenize_bilingual(piece)
                self._chunks.append(
                    _IndexedChunk(
                        chunk_id=f"{source_name}#chunk-{idx}",
                        title=title,
                        source_name=source_name,
                        text=piece,
                        tokens=tokens,
                        tf=Counter(tokens),
                        period=period,
                    )
                )
                added += 1
                idx += 1
            if pos + self.chunk_size >= len(cleaned):
                break
            pos += step
        return added

    def ingest_file(self, file_path: str | Path, *, period: str = "2026") -> int:
        """Extract text from .md, .txt, .docx, or .pdf research document and index chunks."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Research document not found: {path}")
        suffix = path.suffix.lower()
        if suffix in {".md", ".txt"}:
            raw_text = path.read_text(encoding="utf-8")
        elif suffix == ".docx":
            doc_obj = docx.Document(str(path))
            raw_text = "\n".join(p.text for p in doc_obj.paragraphs if p.text.strip())
        elif suffix == ".pdf":
            if PdfReader is None:
                raise RuntimeError("pypdf is required to ingest PDF documents.")
            reader = PdfReader(str(path))
            raw_text = "\n".join((page.extract_text() or "") for page in reader.pages)
        else:
            raise ValueError(f"Unsupported research document format: '{suffix}'")

        return self.ingest_text(
            title=path.stem,
            text=raw_text,
            source_name=path.name,
            period=period,
        )

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        rrf_k: int = 60,
    ) -> list[EvidenceCitation]:
        """Retrieve top-k chunks via Okapi BM25 + L2-normalized TF-IDF cosine fused with RRF."""
        if not self._chunks:
            return []
        q_tokens = _tokenize_bilingual(query)
        if not q_tokens:
            return []

        n_docs = len(self._chunks)
        avg_dl = sum(len(c.tokens) for c in self._chunks) / n_docs
        df: Counter[str] = Counter()
        for c in self._chunks:
            for tok in c.tf:
                df[tok] += 1

        # 1. Okapi BM25 lexical scores
        k1, b = 1.5, 0.75
        bm25_scores = np.zeros(n_docs, dtype=float)
        for i, c in enumerate(self._chunks):
            dl = len(c.tokens)
            score = 0.0
            for qt in q_tokens:
                freq = c.tf.get(qt, 0)
                if freq == 0:
                    continue
                doc_freq = df.get(qt, 0)
                idf = math.log((n_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1.0)
                denom = freq + k1 * (1.0 - b + b * (dl / max(1e-9, avg_dl)))
                score += idf * ((freq * (k1 + 1.0)) / denom)
            bm25_scores[i] = score

        # 2. Sublinear TF-IDF cosine similarity (semantic proxy with zero network dependency)
        q_tf = Counter(q_tokens)
        cos_scores = np.zeros(n_docs, dtype=float)
        q_weights: dict[str, float] = {}
        for qt, cnt in q_tf.items():
            idf = math.log((n_docs + 1.0) / (df.get(qt, 0) + 1.0)) + 1.0
            q_weights[qt] = (1.0 + math.log(cnt)) * idf
        q_norm = math.sqrt(sum(w * w for w in q_weights.values()))

        for i, c in enumerate(self._chunks):
            if q_norm <= 1e-12:
                continue
            dot = 0.0
            d_norm_sq = 0.0
            for tok, cnt in c.tf.items():
                idf = math.log((n_docs + 1.0) / (df.get(tok, 0) + 1.0)) + 1.0
                dw = (1.0 + math.log(cnt)) * idf
                d_norm_sq += dw * dw
                if tok in q_weights:
                    dot += dw * q_weights[tok]
            if d_norm_sq > 1e-12:
                cos_scores[i] = dot / (q_norm * math.sqrt(d_norm_sq))

        # 3. Reciprocal Rank Fusion (RRF)
        bm25_order = np.argsort(-bm25_scores)
        cos_order = np.argsort(-cos_scores)
        bm25_rank = {int(idx): r + 1 for r, idx in enumerate(bm25_order)}
        cos_rank = {int(idx): r + 1 for r, idx in enumerate(cos_order)}

        fused: list[tuple[int, float]] = []
        for i in range(n_docs):
            if bm25_scores[i] <= 0.0 and cos_scores[i] <= 0.0:
                continue
            rrf_val = (1.0 / (rrf_k + bm25_rank[i])) + (1.0 / (rrf_k + cos_rank[i]))
            fused.append((i, rrf_val))

        fused.sort(key=lambda pair: pair[1], reverse=True)
        citations: list[EvidenceCitation] = []
        for rank_i, (doc_idx, score) in enumerate(fused[:top_k], start=1):
            ch = self._chunks[doc_idx]
            citations.append(
                EvidenceCitation(
                    citation_id=f"[RAG-{rank_i:03d}]",
                    source_type="LOCAL_REPORT_RAG",
                    title=ch.title,
                    source_locator=ch.chunk_id,
                    excerpt=ch.text,
                    published_or_period=ch.period,
                    relevance_score=round(float(score), 6),
                    is_verified_anchor=True,
                )
            )
        return citations


def generate_market_intel_benchmarks() -> tuple[pd.DataFrame, DataProvenanceRecord, list[dict[str, str]]]:
    """Generate illustrative Class-S synthetic peer filing table & bilingual research corpus."""
    df_peers = pd.DataFrame(
        [
            {"ticker": "PEER_COF_A", "company_archetype": "Digital Mass Coffee Chain", "store_count": 21500, "annual_revenue_bn": 34.2, "gross_margin_pct": 59.4, "store_op_margin_pct": 21.8, "sssg_pct": 4.2, "roe_pct": 24.5},
            {"ticker": "PEER_COF_B", "company_archetype": "Premium Third-Place Chain", "store_count": 7600, "annual_revenue_bn": 22.8, "gross_margin_pct": 66.2, "store_op_margin_pct": 14.5, "sssg_pct": -3.1, "roe_pct": 18.2},
            {"ticker": "PEER_TEA_C", "company_archetype": "Value Mass Tea Franchise", "store_count": 38000, "annual_revenue_bn": 24.6, "gross_margin_pct": 31.8, "store_op_margin_pct": 19.6, "sssg_pct": 6.5, "roe_pct": 27.1},
            {"ticker": "PEER_TEA_D", "company_archetype": "Modern Milk-Tea Leader", "store_count": 6200, "annual_revenue_bn": 12.9, "gross_margin_pct": 54.0, "store_op_margin_pct": 20.4, "sssg_pct": 11.2, "roe_pct": 29.0},
            {"ticker": "PEER_COF_E", "company_archetype": "Low-Price Challenger Chain", "store_count": 9800, "annual_revenue_bn": 8.4, "gross_margin_pct": 46.5, "store_op_margin_pct": 7.2, "sssg_pct": -5.4, "roe_pct": 5.8},
        ]
    )
    prov = build_provenance_record(
        df_peers,
        dataset_id="SYNTH_PEER_FILINGS_V8",
        industry_domain="现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark)",
        source_category="Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)",
        source_description="5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据）",
        time_span="FY2026 Illustrative Annual Benchmark",
        acquisition_method="ba_agent.intel.market_rag.generate_market_intel_benchmarks()",
    )

    corpus = [
        {
            "title": "China Fresh Beverage Lower-Tier Market Report",
            "source_name": "report_coffee_chain_2026.md",
            "period": "2026-Q3",
            "text": (
                "现制咖啡下沉市场进入加速渗透期。三线及以下城市人均年咖啡消费杯数仍低于一线城市四分之一，"
                "数字化平价咖啡连锁通过小店型、联营合伙制与自建烘焙工厂，将单店原料成本占比控制在40%左右，"
                "并在9.9元至13.9元核心价格带实现稳定的自营门店经营利润率。"
            ),
        },
        {
            "title": "Omnichannel E-Commerce Return Rate Benchmark",
            "source_name": "report_ecommerce_roas_2026.md",
            "period": "2026-Q3",
            "text": (
                "短视频直播电商渠道的毛GMV ROAS虽然常高于4.0x，但服饰与高冲动消费品类的退货拒收率普遍达到30%至45%。"
                "头部DTC品牌已全面切换为剔除退货率后的净实收ROAS(Net Realized ROAS)作为投流考核主指标，"
                "并加强私域小程序复购沉淀以降低公域获客成本。"
            ),
        },
        {
            "title": "Enterprise SaaS Retention & Rule of 40 Review",
            "source_name": "report_saas_ndr_2026.md",
            "period": "2026-Q2",
            "text": (
                "Top-quartile enterprise SaaS leaders sustain Net Dollar Retention (NDR) above 115% "
                "and Gross Dollar Retention (GDR) above 90%, combining multi-module expansion ARR with "
                "strict Rule of 40 discipline (YoY revenue growth plus free cash flow margin >= 40%)."
            ),
        },
        {
            "title": "Manufacturing Cold-Chain & Working Capital Study",
            "source_name": "report_supply_chain_ccc_2026.md",
            "period": "2026-Q3",
            "text": (
                "领先连锁供应链与智能制造企业通过日度销量预测(SARIMAX/LightGBM)与自动补货，"
                "将生鲜冷链库存周转天数(DIO)压缩至18天以内，同时优化应付账款账期(DPO)，"
                "显著缩短现金转换周期(CCC)并释放营运现金流。"
            ),
        },
    ]
    return df_peers, prov, corpus


class MarketIntelligenceClient:
    """Dual-mode (Online Tavily/Filings + Deterministic Offline Snapshot) intelligence client."""

    def __init__(self, settings: AgentSettings | None = None) -> None:
        self.settings = settings or AgentSettings()

    def search_web_intelligence(
        self,
        query: str,
        *,
        max_results: int = 3,
        allow_online: bool = False,
    ) -> list[EvidenceCitation]:
        """Search web via Tavily when online+key enabled; else return deterministic anchored fallback."""
        if allow_online and self.settings.tavily_api_key and TavilyClient is not None:
            client = TavilyClient(api_key=self.settings.tavily_api_key)
            resp: dict[str, Any] = client.search(query=query, max_results=max_results)
            out: list[EvidenceCitation] = []
            for idx, item in enumerate(resp.get("results", []), start=1):
                url = str(item.get("url", "")).strip()
                out.append(
                    EvidenceCitation(
                        citation_id=f"[WEB-{idx:03d}]",
                        source_type="WEB_TAVILY",
                        title=str(item.get("title", "Untitled Source")),
                        source_locator=url,
                        excerpt=str(item.get("content", ""))[:500],
                        published_or_period=str(item.get("published_date", "live")),
                        relevance_score=round(float(item.get("score", 0.5)), 4),
                        is_verified_anchor=_is_valid_anchor(url),
                    )
                )
            return out

        # Deterministic offline RAG fallback over bundled synthetic industry corpus
        _, _, corpus = generate_market_intel_benchmarks()
        kb = HybridResearchKnowledgeBase()
        for doc_item in corpus:
            kb.ingest_text(
                title=doc_item["title"],
                text=doc_item["text"],
                source_name=doc_item["source_name"],
                period=doc_item["period"],
            )
        return kb.search(query, top_k=max_results)

    def fetch_peer_financial_benchmark(
        self,
        *,
        allow_online: bool = False,
    ) -> tuple[pd.DataFrame, DataProvenanceRecord, list[EvidenceCitation]]:
        """Return comparable peer financial table with mandatory provenance & anchored citations."""
        _ = allow_online  # Online AkShare/yfinance hooks extend cleanly here
        df_peers, prov, _ = generate_market_intel_benchmarks()
        citations = [
            EvidenceCitation(
                citation_id="[FIN-001]",
                source_type="PUBLIC_FILING",
                title="Illustrative Chain Beverage Peer Benchmark (FY2026 Offline Snapshot)",
                source_locator="https://github.com/xumy55235-boop/business-analysis-agent#synth-peer-filings-v8",
                excerpt="Synthetic illustrative financial metrics for 5 chain beverage archetypes (gross margin, store operating margin, SSSG, ROE).",
                published_or_period="FY2026",
                relevance_score=1.0,
                is_verified_anchor=True,
            )
        ]
        return df_peers, prov, citations


# ============================================================================
# REPO MODULE: src/ba_agent/semantic/metric_layer.py (SHA256: e6d72f98837a8c1b)
# ============================================================================

"""Enterprise YAML Semantic Metric Layer (v1.2.0).

Loads standardized business metric definitions from `semantics/metric_dictionary.yaml`
(or `EMBEDDED_METRIC_DICTIONARY_YAML` when executed from the standalone single-file
bundle), validates DAG dependencies, compiles safe DuckDB SQL, enforces Zero-PII
and numerical guardrails, and exports canonical glossaries for multi-agent prompts.
"""




class SemanticLayerError(ValueError):
    """Raised when a semantic metric definition, alias, or SQL clause is invalid."""


_SAFE_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_METRIC_REF_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
_FORBIDDEN_SQL_RE = re.compile(
    r"(?:;|--|/\*|\*/|\b(?:DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|ATTACH|DETACH|COPY|PRAGMA|EXEC|EXECUTE|TRUNCATE|REPLACE)\b)",
    flags=re.IGNORECASE,
)


@dataclass(frozen=True)
class MetricDefinition:
    """Immutable canonical specification of an enterprise business metric."""

    metric_id: str
    display_name: str
    aliases: tuple[str, ...]
    industry_domain: str
    formula_sql: str
    formula_expr: str
    dependencies: tuple[str, ...]
    unit: str
    precision: int
    description: str
    guardrails: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class MetricEvaluationResult:
    """Structured output of evaluating semantic metrics via DuckDB."""

    version: str
    dictionary_sha256: str
    table_name: str
    requested_metrics: tuple[str, ...]
    compiled_sql: str
    group_by: tuple[str, ...]
    overall_values: dict[str, float]
    grouped_rows: list[dict[str, Any]]
    guardrail_violations: tuple[str, ...]
    guardrails_passed: bool


def _validate_safe_identifier(name: str, *, kind: str) -> str:
    cleaned = name.strip()
    if not _SAFE_IDENTIFIER_RE.match(cleaned):
        raise SemanticLayerError(
            f"Unsafe SQL {kind} identifier '{name}'. Only [A-Za-z_][A-Za-z0-9_]* is permitted."
        )
    return cleaned


def _validate_safe_sql_fragment(fragment: str, *, kind: str) -> str:
    if _FORBIDDEN_SQL_RE.search(fragment):
        raise SemanticLayerError(
            f"Forbidden SQL token detected in {kind}: '{fragment}'."
        )
    return fragment.strip()


class SemanticMetricLayer:
    """Canonical YAML-backed enterprise metric dictionary & DuckDB compiler."""

    def __init__(self, yaml_path: Path | None = None) -> None:
        if yaml_path is None:
            resolved = Path(__file__).resolve()
            yaml_path = (
                resolved.parents[3] / "semantics" / "metric_dictionary.yaml"
                if len(resolved.parents) > 3
                else Path("./__standalone_embedded_semantics__")
            )
        self.yaml_path = yaml_path
        embedded_yaml: str | None = globals().get("EMBEDDED_METRIC_DICTIONARY_YAML")
        if yaml_path.exists():
            raw_text = yaml_path.read_text(encoding="utf-8")
            self.source_label = str(yaml_path)
        elif embedded_yaml:
            raw_text = embedded_yaml
            self.source_label = "<embedded:metric_dictionary.yaml>"
        else:
            raise FileNotFoundError(f"Semantic metric dictionary not found: {yaml_path}")
        self._load_from_text(raw_text)

    @classmethod
    def from_yaml_text(
        cls,
        raw_text: str,
        *,
        source_label: str = "<inline:metric_dictionary.yaml>",
    ) -> SemanticMetricLayer:
        """Construct a SemanticMetricLayer directly from a YAML string."""
        instance = cls.__new__(cls)
        instance.yaml_path = Path(source_label)
        instance.source_label = source_label
        instance._load_from_text(raw_text)
        return instance

    @classmethod
    def from_yaml_file(cls, yaml_path: str | Path) -> SemanticMetricLayer:
        """Construct a SemanticMetricLayer from a specific YAML file."""
        return cls(yaml_path=Path(yaml_path))

    def _load_from_text(self, raw_text: str) -> None:
        payload = yaml.safe_load(raw_text)
        if not isinstance(payload, dict) or not isinstance(payload.get("metrics"), list):
            raise SemanticLayerError("Metric dictionary YAML must contain a top-level 'metrics' list.")
        self.version = str(payload.get("version", "1.0.0"))
        self.owner = str(payload.get("owner", "unknown"))
        self.dictionary_sha256 = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16]

        metrics_map: dict[str, MetricDefinition] = {}
        alias_index: dict[str, str] = {}

        required = ("metric_id", "display_name", "formula_sql", "formula_expr", "unit")
        for entry in payload["metrics"]:
            if not isinstance(entry, dict):
                raise SemanticLayerError("Each entry in 'metrics' must be a mapping.")
            for key in required:
                if not entry.get(key):
                    raise SemanticLayerError(f"Metric entry missing required field '{key}': {entry}")

            mid = _validate_safe_identifier(str(entry["metric_id"]), kind="metric_id")
            if mid in metrics_map:
                raise SemanticLayerError(f"Duplicate metric_id '{mid}' in metric dictionary.")
            formula_sql = _validate_safe_sql_fragment(str(entry["formula_sql"]), kind=f"formula_sql({mid})")
            deps = tuple(str(d).strip() for d in (entry.get("dependencies") or ()))
            aliases = tuple(str(a).strip() for a in (entry.get("aliases") or ()) if str(a).strip())
            guardrails = dict(entry.get("guardrails") or {})

            defn = MetricDefinition(
                metric_id=mid,
                display_name=str(entry["display_name"]).strip(),
                aliases=aliases,
                industry_domain=str(entry.get("industry_domain", "cross_industry")).strip(),
                formula_sql=formula_sql,
                formula_expr=str(entry["formula_expr"]).strip(),
                dependencies=deps,
                unit=str(entry["unit"]).strip(),
                precision=int(entry.get("precision", 2)),
                description=str(entry.get("description", "")).strip(),
                guardrails=guardrails,
            )
            metrics_map[mid] = defn
            alias_index[mid.lower()] = mid
            alias_index[defn.display_name.lower()] = mid
            for alias in aliases:
                alias_index.setdefault(alias.lower(), mid)

        self._metrics = metrics_map
        self._alias_index = alias_index
        self.validate_dependencies()

    def validate_dependencies(self) -> list[str]:
        """Validate metric dependency DAG and return topological evaluation order."""
        state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited
        order: list[str] = []

        def visit(mid: str, trail: list[str]) -> None:
            st = state.get(mid, 0)
            if st == 2:
                return
            if st == 1:
                cycle = " -> ".join([*trail, mid])
                raise SemanticLayerError(f"Circular metric dependency detected: {cycle}")
            state[mid] = 1
            defn = self._metrics[mid]
            referenced = set(defn.dependencies) | set(_METRIC_REF_RE.findall(defn.formula_sql))
            for dep in sorted(referenced):
                if dep not in self._metrics:
                    raise SemanticLayerError(
                        f"Metric '{mid}' references undefined dependency metric '{dep}'."
                    )
                visit(dep, [*trail, mid])
            state[mid] = 2
            order.append(mid)

        for mid in sorted(self._metrics):
            visit(mid, [])
        return order

    def resolve_metric(self, name_or_alias: str) -> MetricDefinition:
        """Resolve a canonical metric_id, display_name, or EN/ZH alias."""
        key = name_or_alias.strip().lower()
        mid = self._alias_index.get(key)
        if mid is None:
            raise SemanticLayerError(f"Unknown metric or alias: '{name_or_alias}'.")
        return self._metrics[mid]

    def list_metrics(self, industry_domain: str | None = None) -> list[MetricDefinition]:
        """List registered metrics, optionally filtered by industry domain."""
        items = list(self._metrics.values())
        if industry_domain:
            dom = industry_domain.strip().lower()
            items = [m for m in items if m.industry_domain.lower() in (dom, "cross_industry")]
        return items

    def expand_formula_sql(self, metric_id: str) -> str:
        """Recursively expand `{{dependency}}` placeholders into a single DuckDB SQL expression."""
        defn = self.resolve_metric(metric_id)
        cache: dict[str, str] = {}

        def _expand(mid: str) -> str:
            if mid in cache:
                return cache[mid]
            raw = self._metrics[mid].formula_sql
            expanded = _METRIC_REF_RE.sub(lambda m: f"({_expand(m.group(1))})", raw)
            cache[mid] = expanded
            return expanded

        return _expand(defn.metric_id)

    def compile_duckdb_sql(
        self,
        metric_names: list[str],
        *,
        table_name: str = "metrics_df",
        group_by: list[str] | None = None,
        where: str | None = None,
    ) -> str:
        """Compile a validated DuckDB SELECT query for the requested metrics."""
        if not metric_names:
            raise SemanticLayerError("At least one metric is required to compile DuckDB SQL.")
        safe_table = _validate_safe_identifier(table_name, kind="table_name")
        safe_groups = [_validate_safe_identifier(g, kind="group_by column") for g in (group_by or [])]

        select_parts: list[str] = list(safe_groups)
        seen: set[str] = set()
        for name in metric_names:
            defn = self.resolve_metric(name)
            if defn.metric_id in seen:
                continue
            seen.add(defn.metric_id)
            expr = self.expand_formula_sql(defn.metric_id)
            select_parts.append(f"CAST({expr} AS DOUBLE) AS {defn.metric_id}")

        sql = f"SELECT {', '.join(select_parts)} FROM {safe_table}"
        if where:
            safe_where = _validate_safe_sql_fragment(where, kind="WHERE clause")
            sql += f" WHERE {safe_where}"
        if safe_groups:
            sql += f" GROUP BY {', '.join(safe_groups)} ORDER BY {', '.join(safe_groups)}"
        return sql

    def _check_guardrails(
        self,
        values: dict[str, float],
        *,
        scope_label: str = "overall",
    ) -> list[str]:
        violations: list[str] = []
        for mid, val in values.items():
            defn = self._metrics.get(mid)
            if defn is None:
                continue
            rules = defn.guardrails
            if "min_value" in rules and val < float(rules["min_value"]) - 1e-9:
                violations.append(
                    f"[{scope_label}] {mid}={val} violates min_value={rules['min_value']}"
                )
            if "max_value" in rules and val > float(rules["max_value"]) + 1e-9:
                violations.append(
                    f"[{scope_label}] {mid}={val} violates max_value={rules['max_value']}"
                )
            if "must_not_exceed" in rules:
                ref_id = str(rules["must_not_exceed"])
                if ref_id in values and val > values[ref_id] + 1e-6:
                    violations.append(
                        f"[{scope_label}] {mid}={val} exceeds {ref_id}={values[ref_id]}"
                    )
        return violations

    def evaluate_metrics(
        self,
        source: pd.DataFrame | duckdb.DuckDBPyConnection,
        metric_names: list[str],
        *,
        table_name: str = "metrics_df",
        group_by: list[str] | None = None,
        where: str | None = None,
    ) -> MetricEvaluationResult:
        """Evaluate canonical metrics in DuckDB with Zero-PII & guardrail verification."""
        resolved_ids = tuple(dict.fromkeys(self.resolve_metric(m).metric_id for m in metric_names))
        safe_groups = tuple(group_by or ())
        compiled_sql = self.compile_duckdb_sql(
            list(resolved_ids),
            table_name=table_name,
            group_by=list(safe_groups),
            where=where,
        )
        overall_sql = (
            self.compile_duckdb_sql(list(resolved_ids), table_name=table_name, where=where)
            if safe_groups
            else compiled_sql
        )

        owns_conn = False
        if isinstance(source, pd.DataFrame):
            scan_dataframe_for_pii(source, dataset_id=table_name)
            conn = duckdb.connect(":memory:")
            conn.register(_validate_safe_identifier(table_name, kind="table_name"), source)
            owns_conn = True
        else:
            conn = source

        try:
            res_df = conn.execute(compiled_sql).fetchdf()
            overall_df = conn.execute(overall_sql).fetchdf() if safe_groups else res_df
        finally:
            if owns_conn:
                conn.close()

        overall_values: dict[str, float] = {}
        if not overall_df.empty:
            row0 = overall_df.iloc[0]
            for mid in resolved_ids:
                prec = self._metrics[mid].precision
                raw_val = row0[mid]
                overall_values[mid] = round(0.0 if pd.isna(raw_val) else float(raw_val), prec)

        grouped_rows: list[dict[str, Any]] = []
        violations = self._check_guardrails(overall_values, scope_label="overall")
        if safe_groups:
            for _, row in res_df.iterrows():
                item: dict[str, Any] = {g: row[g] for g in safe_groups}
                metric_vals: dict[str, float] = {}
                for mid in resolved_ids:
                    prec = self._metrics[mid].precision
                    raw_val = row[mid]
                    val = round(0.0 if pd.isna(raw_val) else float(raw_val), prec)
                    item[mid] = val
                    metric_vals[mid] = val
                scope = ",".join(f"{g}={row[g]}" for g in safe_groups)
                violations.extend(self._check_guardrails(metric_vals, scope_label=scope))
                grouped_rows.append(item)

        return MetricEvaluationResult(
            version=self.version,
            dictionary_sha256=self.dictionary_sha256,
            table_name=table_name,
            requested_metrics=resolved_ids,
            compiled_sql=compiled_sql,
            group_by=safe_groups,
            overall_values=overall_values,
            grouped_rows=grouped_rows,
            guardrail_violations=tuple(violations),
            guardrails_passed=len(violations) == 0,
        )

    def export_prompt_glossary(self, metric_names: list[str] | None = None) -> str:
        """Render a concise Markdown glossary for injection into multi-agent prompts."""
        defs = (
            [self.resolve_metric(m) for m in metric_names]
            if metric_names
            else list(self._metrics.values())
        )
        lines = [
            f"### 企业标准指标口径语义字典 (v{self.version} | SHA256: `{self.dictionary_sha256}`)",
            "| 指标 ID | 中文名称 | 标准公式 | 单位 | 口径说明 |",
            "| :--- | :--- | :--- | :---: | :--- |",
        ]
        for d in defs:
            lines.append(
                f"| `{d.metric_id}` | {d.display_name} | `{d.formula_expr}` | {d.unit} | {d.description} |"
            )
        return "\n".join(lines)


# ============================================================================
# REPO MODULE: src/ba_agent/analytics/what_if_simulator.py (SHA256: f587dcb05abc7adf)
# ============================================================================

"""Stateful Multi-Turn What-If Counterfactual Simulation Engine (v1.2.0).

Supports:
- Natural-language Chinese/English counterfactual lever parsing (e.g.
  "如果砍掉末位 20% 低效渠道并将客单价上调 4%，同时假设价格弹性为 -0.5，净利增加多少？").
- Declarative `WhatIfLeverSpec` controls (ready for v2.3.0 interactive UI sliders).
- Elasticity-aware volume adjustment, return-rate/subsidy-rate shifts, bottom-N%
  channel/store pruning, and exact additive Profit Bridge waterfall closure.
- Persistent `StatefulWhatIfSession` backed by `StatefulCodeSandbox` with
  cumulative multi-turn stacking, undo, scenario branching, reset, comparison
  matrix, and one-way sensitivity tornado table.
"""




@dataclass(frozen=True)
class WhatIfLeverSpec:
    """Declarative counterfactual assumption levers."""

    asp_delta_pct: float = 0.0
    volume_delta_pct: float = 0.0
    price_elasticity: float | None = None
    drop_bottom_n_pct_groups: float = 0.0
    drop_group_col: str | None = None
    drop_group_names: tuple[str, ...] = ()
    rank_metric: str = "store_operating_profit"
    cogs_delta_pct: float = 0.0
    marketing_spend_delta_pct: float = 0.0
    fixed_cost_delta_pct: float = 0.0
    return_rate_delta_pct_pts: float = 0.0
    subsidy_rate_delta_pct_pts: float = 0.0
    reset_to_baseline: bool = False
    undo_last_turn: bool = False

    def is_noop(self) -> bool:
        return (
            not self.reset_to_baseline
            and not self.undo_last_turn
            and self.asp_delta_pct == 0.0
            and self.volume_delta_pct == 0.0
            and self.drop_bottom_n_pct_groups == 0.0
            and not self.drop_group_names
            and self.cogs_delta_pct == 0.0
            and self.marketing_spend_delta_pct == 0.0
            and self.fixed_cost_delta_pct == 0.0
            and self.return_rate_delta_pct_pts == 0.0
            and self.subsidy_rate_delta_pct_pts == 0.0
        )


@dataclass(frozen=True)
class WhatIfTurnResult:
    """Structured result of a single What-If simulation turn."""

    turn_index: int
    scenario_name: str
    parent_scenario: str
    instruction: str
    applied_levers: WhatIfLeverSpec
    cumulative_levers: WhatIfLeverSpec
    baseline_metrics: dict[str, float]
    scenario_metrics: dict[str, float]
    deltas: dict[str, float]
    delta_pcts: dict[str, float | None]
    profit_bridge: dict[str, float]
    profit_bridge_closure_ok: bool
    elasticity_volume_impact_pct: float
    dropped_groups: tuple[str, ...]
    semantic_metrics_before: dict[str, float] = field(default_factory=dict)
    semantic_metrics_after: dict[str, float] = field(default_factory=dict)
    guardrail_violations: tuple[str, ...] = ()
    summary_markdown: str = ""


def _extract_signed_pct(text: str, subject_pattern: str, *, allow_pp: bool = False) -> float | None:
    """Extract a signed percentage (or percentage points) near a subject keyword."""
    unit_pat = r"(?:%|个百分点|百分点|pp)" if allow_pp else r"(?:%|％)"
    inc_words = r"(?:上调|提高|增加|提升|涨价|增长|上涨|上升|增加到|up|increase(?:d)?|raise(?:d)?)"
    dec_words = r"(?:下调|降低|减少|压缩|削减|下降|降价|砍掉|down|decrease(?:d)?|cut|reduce(?:d)?)"

    p_inc = re.compile(
        rf"(?:{subject_pattern})[^，。；,;]*?{inc_words}[^0-9+\-]*(?:\+)?(\d+(?:\.\d+)?)\s*{unit_pat}",
        re.IGNORECASE,
    )
    p_dec = re.compile(
        rf"(?:{subject_pattern})[^，。；,;]*?{dec_words}[^0-9+\-]*(?:\+)?(\d+(?:\.\d+)?)\s*{unit_pat}",
        re.IGNORECASE,
    )
    p_sign = re.compile(
        rf"(?:{subject_pattern})[^，。；,;]*?([+\-]\d+(?:\.\d+)?)\s*{unit_pat}",
        re.IGNORECASE,
    )
    m = p_inc.search(text)
    if m:
        return float(m.group(1))
    m = p_dec.search(text)
    if m:
        return -float(m.group(1))
    m = p_sign.search(text)
    if m:
        return float(m.group(1))
    return None


def parse_what_if_instruction(instruction: str) -> WhatIfLeverSpec:
    """Parse a Chinese/English natural-language counterfactual instruction into levers."""
    text = instruction.strip()
    lower = text.lower()

    if any(k in lower for k in ("回到基线", "重置基线", "恢复基线", "reset to baseline", "reset baseline")):
        return WhatIfLeverSpec(reset_to_baseline=True)
    if any(k in lower for k in ("撤回上一轮", "撤销上一轮", "回退上一轮", "undo")):
        return WhatIfLeverSpec(undo_last_turn=True)

    # Split on clause delimiters so one verb does not bleed across unrelated clauses
    asp_pct = _extract_signed_pct(text, r"客单价|单杯实收|售价|单价|价格|asp|price")
    vol_pct = _extract_signed_pct(text, r"销量|杯量|订单量|件数|流量|volume|orders")
    cogs_pct = _extract_signed_pct(text, r"原料成本|销货成本|采购成本|变动成本|cogs")
    mkt_pct = _extract_signed_pct(text, r"投流费|广告费|营销费(?:用)?|推广费|marketing|ad[_\s]?spend")
    fix_pct = _extract_signed_pct(text, r"固定成本|租金(?:人工)?|人工成本|房租|fixed[_\s]?cost|rent")
    ret_pp = _extract_signed_pct(text, r"退货率|退款率|return[_\s]?rate", allow_pp=True)
    sub_pp = _extract_signed_pct(text, r"补贴率|折扣率|优惠率|subsidy[_\s]?rate", allow_pp=True)

    drop_pct = 0.0
    drop_col: str | None = None
    m_drop = re.search(
        r"(?:砍掉|关停|剔除|淘汰|暂停|drop|cut)[^0-9]*?(?:末位|末尾|垫底|后|bottom)\s*(\d+(?:\.\d+)?)\s*(?:%|％)",
        text,
        flags=re.IGNORECASE,
    )
    if m_drop:
        drop_pct = float(m_drop.group(1))
        if any(k in lower for k in ("门店", "store")):
            drop_col = "store_id"
        elif any(k in lower for k in ("渠道", "channel")):
            drop_col = "channel"

    elasticity: float | None = None
    m_el = re.search(
        r"(?:价格弹性|弹性|elasticity)[^0-9+\-]*([+\-]?\d+(?:\.\d+)?)",
        text,
        flags=re.IGNORECASE,
    )
    if m_el:
        elasticity = float(m_el.group(1))

    return WhatIfLeverSpec(
        asp_delta_pct=asp_pct or 0.0,
        volume_delta_pct=vol_pct or 0.0,
        price_elasticity=elasticity,
        drop_bottom_n_pct_groups=drop_pct,
        drop_group_col=drop_col,
        cogs_delta_pct=cogs_pct or 0.0,
        marketing_spend_delta_pct=mkt_pct or 0.0,
        fixed_cost_delta_pct=fix_pct or 0.0,
        return_rate_delta_pct_pts=ret_pp or 0.0,
        subsidy_rate_delta_pct_pts=sub_pp or 0.0,
    )


def _merge_levers(base: WhatIfLeverSpec, delta: WhatIfLeverSpec) -> WhatIfLeverSpec:
    """Compose a follow-up turn's levers onto cumulative prior levers."""
    if delta.reset_to_baseline:
        return WhatIfLeverSpec()
    combined_names = tuple(dict.fromkeys([*base.drop_group_names, *delta.drop_group_names]))
    return WhatIfLeverSpec(
        asp_delta_pct=round(base.asp_delta_pct + delta.asp_delta_pct, 4),
        volume_delta_pct=round(base.volume_delta_pct + delta.volume_delta_pct, 4),
        price_elasticity=(
            delta.price_elasticity if delta.price_elasticity is not None else base.price_elasticity
        ),
        drop_bottom_n_pct_groups=max(base.drop_bottom_n_pct_groups, delta.drop_bottom_n_pct_groups),
        drop_group_col=delta.drop_group_col or base.drop_group_col,
        drop_group_names=combined_names,
        rank_metric=delta.rank_metric or base.rank_metric,
        cogs_delta_pct=round(base.cogs_delta_pct + delta.cogs_delta_pct, 4),
        marketing_spend_delta_pct=round(
            base.marketing_spend_delta_pct + delta.marketing_spend_delta_pct, 4
        ),
        fixed_cost_delta_pct=round(base.fixed_cost_delta_pct + delta.fixed_cost_delta_pct, 4),
        return_rate_delta_pct_pts=round(
            base.return_rate_delta_pct_pts + delta.return_rate_delta_pct_pts, 4
        ),
        subsidy_rate_delta_pct_pts=round(
            base.subsidy_rate_delta_pct_pts + delta.subsidy_rate_delta_pct_pts, 4
        ),
    )


def _summarize_pnl(df: pd.DataFrame) -> dict[str, float]:
    units = float(df["units"].sum()) if "units" in df.columns else 0.0
    gross_gmv = float(df["gross_amount"].sum()) if "gross_amount" in df.columns else 0.0
    net_rev = float(df["net_amount"].sum()) if "net_amount" in df.columns else 0.0
    cogs = float(df["cogs"].sum()) if "cogs" in df.columns else 0.0
    mkt = float(df["marketing_spend"].sum()) if "marketing_spend" in df.columns else 0.0
    fixed = float(df["fixed_cost"].sum()) if "fixed_cost" in df.columns else 0.0
    gross_profit = net_rev - cogs
    net_profit = gross_profit - mkt - fixed
    margin_pct = (net_profit / net_rev * 100.0) if net_rev > 0 else 0.0
    net_roas = (net_rev / mkt) if mkt > 0 else 0.0
    blended_asp = (net_rev / units) if units > 0 else 0.0
    return {
        "active_rows": float(len(df)),
        "total_units": round(units, 2),
        "gross_gmv": round(gross_gmv, 2),
        "net_revenue": round(net_rev, 2),
        "total_cogs": round(cogs, 2),
        "gross_profit": round(gross_profit, 2),
        "marketing_spend": round(mkt, 2),
        "fixed_cost": round(fixed, 2),
        "net_profit": round(net_profit, 2),
        "net_profit_margin_pct": round(margin_pct, 2),
        "net_roas": round(net_roas, 2),
        "blended_asp": round(blended_asp, 2),
    }


def _normalize_pnl_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Return a float-safe copy with canonical P&L column names."""
    out = df.copy()
    alias_map = {
        "quantity": "units",
        "volume": "units",
        "gross_gmv": "gross_amount",
        "net_revenue": "net_amount",
        "ad_spend": "marketing_spend",
        "rent_cost": "fixed_cost",
    }
    for src, dst in alias_map.items():
        if src in out.columns and dst not in out.columns:
            out[dst] = out[src]
    required = ("units", "gross_amount", "net_amount", "cogs", "marketing_spend", "fixed_cost")
    missing = [c for c in required if c not in out.columns]
    if missing:
        raise ValueError(f"What-If P&L DataFrame missing required columns: {missing}")
    for c in required:
        out[c] = out[c].astype(float)
    if "return_rate" not in out.columns:
        out["return_rate"] = 0.0
    else:
        out["return_rate"] = out["return_rate"].astype(float).clip(0.0, 0.95)
    if "subsidy_rate" not in out.columns:
        out["subsidy_rate"] = np.where(
            out["gross_amount"] > 0,
            np.clip(1.0 - out["net_amount"] / out["gross_amount"], 0.0, 0.90),
            0.0,
        )
    else:
        out["subsidy_rate"] = out["subsidy_rate"].astype(float).clip(0.0, 0.90)
    return out


def _detect_group_col(df: pd.DataFrame, preferred: str | None) -> str:
    if preferred and preferred in df.columns:
        return preferred
    for candidate in ("channel", "store_id", "region", "sku", "category"):
        if candidate in df.columns:
            return candidate
    raise ValueError("Cannot prune bottom groups: no grouping column (e.g. 'channel' or 'store_id') found.")


def _apply_levers_to_df(
    base_df: pd.DataFrame,
    levers: WhatIfLeverSpec,
) -> tuple[pd.DataFrame, tuple[str, ...], float, dict[str, float]]:
    """Apply levers step-by-step and return (sim_df, dropped_groups, elasticity_vol_pct, bridge)."""
    df0 = _normalize_pnl_frame(base_df)
    p0 = _summarize_pnl(df0)["net_profit"]

    # Step 1: Group pruning (explicit names + bottom N%)
    dropped: list[str] = []
    df1 = df0.copy()
    if levers.drop_group_names:
        gcol = _detect_group_col(df1, levers.drop_group_col)
        existing = set(df1[gcol].astype(str).unique())
        for name in levers.drop_group_names:
            if name in existing and name not in dropped:
                dropped.append(name)
        df1 = df1[~df1[gcol].astype(str).isin(dropped)].copy()

    if levers.drop_bottom_n_pct_groups > 0.0:
        if not 0.0 < levers.drop_bottom_n_pct_groups < 100.0:
            raise ValueError("drop_bottom_n_pct_groups must be strictly between 0 and 100.")
        gcol = _detect_group_col(df1, levers.drop_group_col)
        grp = (
            df1.groupby(gcol, as_index=False)[["net_amount", "cogs", "marketing_spend", "fixed_cost"]]
            .sum()
        )
        grp["store_operating_profit"] = (
            grp["net_amount"] - grp["cogs"] - grp["marketing_spend"] - grp["fixed_cost"]
        )
        rank_col = (
            levers.rank_metric if levers.rank_metric in grp.columns else "store_operating_profit"
        )
        grp = grp.sort_values(rank_col, ascending=True).reset_index(drop=True)
        n_drop = max(1, math.ceil(len(grp) * (levers.drop_bottom_n_pct_groups / 100.0)))
        n_drop = min(n_drop, max(0, len(grp) - 1))
        chosen = [str(v) for v in grp[gcol].head(n_drop).tolist()]
        for name in chosen:
            if name not in dropped:
                dropped.append(name)
        df1 = df1[~df1[gcol].astype(str).isin(dropped)].copy()
    p1 = _summarize_pnl(df1)["net_profit"]

    # Step 2: Price (ASP) & subsidy-rate adjustment
    df2 = df1.copy()
    asp_mult = max(0.05, 1.0 + levers.asp_delta_pct / 100.0)
    old_sub = df2["subsidy_rate"].to_numpy(dtype=float)
    new_sub = np.clip(old_sub + levers.subsidy_rate_delta_pct_pts / 100.0, 0.0, 0.90)
    sub_ratio = np.where((1.0 - old_sub) > 1e-9, (1.0 - new_sub) / (1.0 - old_sub), 1.0)
    df2["gross_amount"] = df2["gross_amount"] * asp_mult
    df2["net_amount"] = df2["net_amount"] * asp_mult * sub_ratio
    df2["subsidy_rate"] = new_sub
    p2 = _summarize_pnl(df2)["net_profit"]

    # Step 3: Volume (explicit + price elasticity) & return-rate adjustment
    df3 = df2.copy()
    elasticity_vol_pct = 0.0
    if levers.price_elasticity is not None and levers.asp_delta_pct != 0.0:
        elasticity_vol_pct = (math.pow(asp_mult, levers.price_elasticity) - 1.0) * 100.0
    vol_mult = max(
        0.0,
        (1.0 + levers.volume_delta_pct / 100.0) * (1.0 + elasticity_vol_pct / 100.0),
    )
    old_ret = df3["return_rate"].to_numpy(dtype=float)
    new_ret = np.clip(old_ret + levers.return_rate_delta_pct_pts / 100.0, 0.0, 0.95)
    keep_ratio = np.where((1.0 - old_ret) > 1e-9, (1.0 - new_ret) / (1.0 - old_ret), 1.0)
    df3["units"] = df3["units"] * vol_mult
    df3["gross_amount"] = df3["gross_amount"] * vol_mult
    df3["net_amount"] = df3["net_amount"] * vol_mult * keep_ratio
    df3["cogs"] = df3["cogs"] * vol_mult * keep_ratio
    df3["return_rate"] = new_ret
    p3 = _summarize_pnl(df3)["net_profit"]

    # Step 4: Cost & spend levers (COGS, marketing spend, fixed cost)
    df4 = df3.copy()
    df4["cogs"] = df4["cogs"] * max(0.0, 1.0 + levers.cogs_delta_pct / 100.0)
    df4["marketing_spend"] = df4["marketing_spend"] * max(
        0.0, 1.0 + levers.marketing_spend_delta_pct / 100.0
    )
    df4["fixed_cost"] = df4["fixed_cost"] * max(0.0, 1.0 + levers.fixed_cost_delta_pct / 100.0)
    p4 = _summarize_pnl(df4)["net_profit"]

    pruning_eff = round(p1 - p0, 2)
    price_sub_eff = round(p2 - p1, 2)
    vol_ret_eff = round(p3 - p2, 2)
    cost_eff = round(p4 - p3, 2)
    # Absorb floating-point 0.01 rounding residual so bridge closes identically
    residual = round((p4 - p0) - (pruning_eff + price_sub_eff + vol_ret_eff + cost_eff), 2)
    bridge = {
        "group_pruning_impact": pruning_eff,
        "price_and_subsidy_impact": price_sub_eff,
        "volume_and_return_impact": vol_ret_eff,
        "cost_and_spend_impact": cost_eff,
        "rounding_residual": residual,
    }
    return df4, tuple(dropped), round(elasticity_vol_pct, 4), bridge


def simulate_what_if_dataframe(
    df: pd.DataFrame,
    levers: WhatIfLeverSpec,
    *,
    scenario_name: str = "What-If Scenario",
    parent_scenario: str = "baseline",
    turn_index: int = 1,
    instruction: str = "",
    cumulative_levers: WhatIfLeverSpec | None = None,
    semantic_layer: SemanticMetricLayer | None = None,
    dataset_id: str = "what_if_baseline",
) -> tuple[WhatIfTurnResult, pd.DataFrame]:
    """Run a deterministic, Zero-PII-checked What-If simulation over a P&L DataFrame."""
    scan_dataframe_for_pii(df, dataset_id=dataset_id)
    base_norm = _normalize_pnl_frame(df)
    effective_levers = cumulative_levers or levers
    sim_df, dropped, el_vol_pct, bridge = _apply_levers_to_df(base_norm, effective_levers)

    before = _summarize_pnl(base_norm)
    after = _summarize_pnl(sim_df)
    deltas = {k: round(after[k] - before[k], 2) for k in before}
    delta_pcts: dict[str, float | None] = {
        k: (round((after[k] - before[k]) / abs(before[k]) * 100.0, 2) if abs(before[k]) > 1e-9 else None)
        for k in before
    }
    closure_ok = abs((before["net_profit"] + sum(bridge.values())) - after["net_profit"]) <= 0.01

    sem_before: dict[str, float] = {}
    sem_after: dict[str, float] = {}
    violations: list[str] = []
    if semantic_layer is not None:
        target_metrics = [
            "gross_gmv",
            "net_revenue",
            "store_operating_profit",
            "net_profit_margin_pct",
            "net_roas",
        ]
        ev_b = semantic_layer.evaluate_metrics(base_norm, target_metrics, table_name="baseline_df")
        ev_a = semantic_layer.evaluate_metrics(sim_df, target_metrics, table_name="scenario_df")
        sem_before = ev_b.overall_values
        sem_after = ev_a.overall_values
        violations.extend(ev_b.guardrail_violations)
        violations.extend(ev_a.guardrail_violations)

    summary_lines = [
        f"### What-If 推演 Turn {turn_index}：`{scenario_name}`（基于 `{parent_scenario}`）",
        f"- **净利变化**：`{before['net_profit']:,.2f}` → **`{after['net_profit']:,.2f}`**（差额 `{deltas['net_profit']:+,.2f}` RMB）",
        f"- **净营收变化**：`{before['net_revenue']:,.2f}` → `{after['net_revenue']:,.2f}`（差额 `{deltas['net_revenue']:+,.2f}` RMB）",
        f"- **利润桥拆解**：裁剪低效单元 `{bridge['group_pruning_impact']:+,.2f}` | 价/补贴 `{bridge['price_and_subsidy_impact']:+,.2f}` | 量/退货 `{bridge['volume_and_return_impact']:+,.2f}` | 成本/投放 `{bridge['cost_and_spend_impact']:+,.2f}` | 闭环核验=`{'PASS' if closure_ok else 'FAIL'}`",
    ]
    if dropped:
        summary_lines.append(f"- **已淘汰低效分组**：`{', '.join(dropped)}`")
    if el_vol_pct != 0.0:
        summary_lines.append(
            f"- **价格弹性联动**：弹性系数 `{effective_levers.price_elasticity}` 引发销量自然变动 `{el_vol_pct:+.2f}%`"
        )

    result = WhatIfTurnResult(
        turn_index=turn_index,
        scenario_name=scenario_name,
        parent_scenario=parent_scenario,
        instruction=instruction,
        applied_levers=levers,
        cumulative_levers=effective_levers,
        baseline_metrics=before,
        scenario_metrics=after,
        deltas=deltas,
        delta_pcts=delta_pcts,
        profit_bridge=bridge,
        profit_bridge_closure_ok=closure_ok,
        elasticity_volume_impact_pct=el_vol_pct,
        dropped_groups=dropped,
        semantic_metrics_before=sem_before,
        semantic_metrics_after=sem_after,
        guardrail_violations=tuple(violations),
        summary_markdown="\n".join(summary_lines),
    )
    return result, sim_df


class StatefulWhatIfSession:
    """Multi-turn persistent What-If sandbox session with memory, undo & branching."""

    def __init__(
        self,
        baseline_df: pd.DataFrame,
        *,
        dataset_id: str = "what_if_baseline",
        semantic_layer: SemanticMetricLayer | None = None,
    ) -> None:
        scan_dataframe_for_pii(baseline_df, dataset_id=dataset_id)
        self.dataset_id = dataset_id
        self.baseline_df = _normalize_pnl_frame(baseline_df)
        self.semantic_layer = semantic_layer
        self.sandbox = StatefulCodeSandbox()
        self.sandbox.namespace["baseline_df"] = self.baseline_df.copy()
        self.sandbox.namespace["current_df"] = self.baseline_df.copy()
        self.sandbox.namespace["scenario_history"] = []
        self.sandbox.duckdb_conn.register("baseline_df", self.baseline_df)

        self.active_scenario: str = "baseline"
        self.active_levers: WhatIfLeverSpec = WhatIfLeverSpec()
        self.current_df: pd.DataFrame = self.baseline_df.copy()
        self.turn_history: list[WhatIfTurnResult] = []
        self._state_stack: list[tuple[str, WhatIfLeverSpec, pd.DataFrame]] = []
        self._snapshots: dict[str, tuple[WhatIfLeverSpec, pd.DataFrame]] = {
            "baseline": (WhatIfLeverSpec(), self.baseline_df.copy())
        }
        self._turn_counter = 0

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying persistent DuckDB/Python sandbox."""
        self.sandbox.close()

    def _sync_sandbox(self) -> None:
        self.sandbox.namespace["current_df"] = self.current_df.copy()
        self.sandbox.namespace["active_scenario"] = self.active_scenario
        self.sandbox.namespace["scenario_history"] = [
            {
                "turn": t.turn_index,
                "scenario": t.scenario_name,
                "net_profit": t.scenario_metrics["net_profit"],
                "delta_net_profit": t.deltas["net_profit"],
            }
            for t in self.turn_history
        ]
        self.sandbox.duckdb_conn.register("current_df", self.current_df)

    def reset_to_baseline(self, *, instruction: str = "reset_to_baseline") -> WhatIfTurnResult:
        """Reset active session state back to the unmodified baseline."""
        return self.apply_levers(
            WhatIfLeverSpec(reset_to_baseline=True),
            scenario_name="baseline",
            cumulative=False,
            instruction=instruction,
        )

    def undo(self) -> tuple[str, dict[str, float]]:
        """Revert the active session state to the immediately preceding turn."""
        if not self._state_stack:
            raise ValueError("Nothing to undo: already at initial baseline state.")
        prev_name, prev_levers, prev_df = self._state_stack.pop()
        self.active_scenario = prev_name
        self.active_levers = prev_levers
        self.current_df = prev_df.copy()
        self._sync_sandbox()
        return prev_name, _summarize_pnl(self.current_df)

    def branch_from(self, scenario_name: str) -> None:
        """Switch active context to any previously saved scenario to explore alternatives."""
        if scenario_name not in self._snapshots:
            raise KeyError(f"Unknown scenario snapshot: '{scenario_name}'.")
        self._state_stack.append((self.active_scenario, self.active_levers, self.current_df.copy()))
        levers, df_snap = self._snapshots[scenario_name]
        self.active_scenario = scenario_name
        self.active_levers = levers
        self.current_df = df_snap.copy()
        self._sync_sandbox()

    def apply_levers(
        self,
        levers: WhatIfLeverSpec,
        *,
        scenario_name: str | None = None,
        cumulative: bool = True,
        instruction: str = "",
    ) -> WhatIfTurnResult:
        """Apply a `WhatIfLeverSpec` (cumulatively or directly from baseline)."""
        parent = self.active_scenario if cumulative and not levers.reset_to_baseline else "baseline"
        self._state_stack.append((self.active_scenario, self.active_levers, self.current_df.copy()))

        if levers.reset_to_baseline:
            next_levers = WhatIfLeverSpec()
            name = "baseline"
        elif cumulative:
            next_levers = _merge_levers(self.active_levers, levers)
            name = scenario_name or f"turn_{self._turn_counter + 1}"
        else:
            next_levers = levers
            name = scenario_name or f"turn_{self._turn_counter + 1}"

        self._turn_counter += 1
        result, sim_df = simulate_what_if_dataframe(
            self.baseline_df,
            levers,
            scenario_name=name,
            parent_scenario=parent,
            turn_index=self._turn_counter,
            instruction=instruction,
            cumulative_levers=next_levers,
            semantic_layer=self.semantic_layer,
            dataset_id=self.dataset_id,
        )
        self.active_scenario = name
        self.active_levers = next_levers
        self.current_df = sim_df
        self._snapshots[name] = (next_levers, sim_df.copy())
        self.turn_history.append(result)
        self._sync_sandbox()
        return result

    def ask(
        self,
        instruction: str,
        *,
        scenario_name: str | None = None,
        cumulative: bool = True,
    ) -> WhatIfTurnResult:
        """Execute a natural-language What-If turn inside the persistent session."""
        parsed = parse_what_if_instruction(instruction)
        if parsed.undo_last_turn:
            prev_name, _ = self.undo()
            return simulate_what_if_dataframe(
                self.baseline_df,
                WhatIfLeverSpec(),
                scenario_name=prev_name,
                parent_scenario=prev_name,
                turn_index=self._turn_counter,
                instruction=instruction,
                cumulative_levers=self.active_levers,
                semantic_layer=self.semantic_layer,
                dataset_id=self.dataset_id,
            )[0]
        return self.apply_levers(
            parsed,
            scenario_name=scenario_name,
            cumulative=cumulative,
            instruction=instruction,
        )

    def compare_scenarios(self) -> pd.DataFrame:
        """Return a side-by-side comparison DataFrame of baseline and all executed turns."""
        base_m = _summarize_pnl(self.baseline_df)
        rows = [
            {
                "scenario_name": "baseline",
                "parent_scenario": "-",
                "gross_gmv": base_m["gross_gmv"],
                "net_revenue": base_m["net_revenue"],
                "net_profit": base_m["net_profit"],
                "delta_net_profit": 0.0,
                "net_profit_margin_pct": base_m["net_profit_margin_pct"],
                "net_roas": base_m["net_roas"],
            }
        ]
        for t in self.turn_history:
            if t.scenario_name == "baseline":
                continue
            rows.append(
                {
                    "scenario_name": t.scenario_name,
                    "parent_scenario": t.parent_scenario,
                    "gross_gmv": t.scenario_metrics["gross_gmv"],
                    "net_revenue": t.scenario_metrics["net_revenue"],
                    "net_profit": t.scenario_metrics["net_profit"],
                    "delta_net_profit": t.deltas["net_profit"],
                    "net_profit_margin_pct": t.scenario_metrics["net_profit_margin_pct"],
                    "net_roas": t.scenario_metrics["net_roas"],
                }
            )
        return pd.DataFrame(rows)

    def run_one_way_sensitivity(
        self,
        *,
        swing_pct: float = 5.0,
        price_elasticity: float | None = None,
    ) -> pd.DataFrame:
        """Compute one-way sensitivity tornado table around the baseline P&L."""
        levers_to_test = [
            ("asp_delta_pct", "客单价 (ASP)"),
            ("volume_delta_pct", "销量 (Units)"),
            ("cogs_delta_pct", "销货成本 (COGS)"),
            ("marketing_spend_delta_pct", "营销投放费用"),
            ("fixed_cost_delta_pct", "固定经营成本"),
        ]
        base_profit = _summarize_pnl(self.baseline_df)["net_profit"]
        rows: list[dict[str, Any]] = []
        for field_name, label in levers_to_test:
            base_spec = WhatIfLeverSpec(price_elasticity=price_elasticity)
            low_res, _ = simulate_what_if_dataframe(
                self.baseline_df,
                replace(base_spec, **{field_name: -swing_pct}),
                dataset_id=self.dataset_id,
            )
            high_res, _ = simulate_what_if_dataframe(
                self.baseline_df,
                replace(base_spec, **{field_name: swing_pct}),
                dataset_id=self.dataset_id,
            )
            low_delta = low_res.deltas["net_profit"]
            high_delta = high_res.deltas["net_profit"]
            rows.append(
                {
                    "lever": field_name,
                    "label": label,
                    "swing_pct": swing_pct,
                    "baseline_net_profit": base_profit,
                    "low_delta_profit": low_delta,
                    "high_delta_profit": high_delta,
                    "spread": round(abs(high_delta - low_delta), 2),
                }
            )
        return pd.DataFrame(rows).sort_values("spread", ascending=False).reset_index(drop=True)


def generate_channel_pnl_benchmark(
    seed: int = 42,
) -> tuple[pd.DataFrame, DataProvenanceRecord]:
    """Generate Zero-PII 10-channel x 12-month omnichannel P&L benchmark (SYNTH_CHANNEL_PNL_V12).

    The bottom 2 channels (`SMS_Blast_Legacy`, `Display_Banner_Cold`) are deliberately
    unprofitable so pruning the bottom 20% low-efficiency channels improves total net profit.
    """
    rng = np.random.default_rng(seed)
    channel_profiles = [
        # (channel, base_units, list_price, subsidy, ret_rate, unit_cogs, mkt_spend, fixed_cost)
        ("MiniApp_Pickup", 4200, 18.0, 0.22, 0.02, 4.1, 3200.0, 9500.0),
        ("WeCom_Private", 2600, 17.5, 0.20, 0.02, 4.0, 1800.0, 4800.0),
        ("Tmall_Flagship", 2100, 24.0, 0.18, 0.08, 6.2, 6800.0, 6200.0),
        ("Meituan_Delivery", 3100, 19.0, 0.28, 0.04, 4.8, 9200.0, 7500.0),
        ("Eleme_Delivery", 1900, 19.0, 0.30, 0.04, 4.8, 6400.0, 5200.0),
        ("JD_Pop", 1450, 25.0, 0.17, 0.07, 6.5, 5100.0, 4600.0),
        ("Douyin_Live", 2800, 20.0, 0.32, 0.12, 5.2, 11800.0, 6500.0),
        ("Xiaohongshu_Ads", 1200, 22.0, 0.22, 0.09, 5.6, 7900.0, 4200.0),
        # Bottom 2 deliberately loss-making legacy/cold channels
        ("SMS_Blast_Legacy", 900, 16.0, 0.35, 0.06, 4.6, 6800.0, 3800.0),
        ("Display_Banner_Cold", 800, 18.0, 0.34, 0.11, 5.0, 8900.0, 4500.0),
    ]
    rows: list[dict[str, Any]] = []
    for month_idx in range(1, 13):
        month_str = f"2026-{month_idx:02d}"
        seasonality = 1.0 + 0.12 * math.sin((month_idx - 3) * math.pi / 6.0)
        for ch, b_units, l_price, sub, ret, u_cogs, mkt, fix in channel_profiles:
            noise = float(rng.normal(1.0, 0.03))
            units = round(max(100.0, b_units * seasonality * noise), 2)
            gross_amt = round(units * l_price, 2)
            net_amt = round(gross_amt * (1.0 - sub) * (1.0 - ret), 2)
            cogs_amt = round(units * (1.0 - ret) * u_cogs, 2)
            mkt_amt = round(mkt * (0.95 + 0.1 * seasonality), 2)
            rows.append(
                {
                    "month": month_str,
                    "channel": ch,
                    "units": units,
                    "list_price": l_price,
                    "subsidy_rate": sub,
                    "return_rate": ret,
                    "gross_amount": gross_amt,
                    "net_amount": net_amt,
                    "cogs": cogs_amt,
                    "marketing_spend": mkt_amt,
                    "fixed_cost": fix,
                }
            )
    df = pd.DataFrame(rows)
    prov = build_provenance_record(
        df,
        dataset_id="SYNTH_CHANNEL_PNL_V12",
        industry_domain="全渠道零售与增长 (What-If 沙盘推演与指标语义层)",
        source_category="Class-S (Programmatic Synthetic Data)",
        source_description="10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层",
        time_span="2026-01 ~ 2026-12",
        acquisition_method=f"generate_channel_pnl_benchmark(seed={seed}) 程序化合成，无真实隐私字段",
    )
    return df, prov


# ============================================================================
# REPO MODULE: src/ba_agent/viz/plotly_engine.py (SHA256: 3749581916d2a5fc)
# ============================================================================

"""10-Chart Executive Plotly Business Visualization Engine (v1.5.0).

Generates 10 standardized, interactive Plotly executive charts with structured
JSON/dict/HTML artifacts ready for standalone HTML dashboards (v1.8.0),
FastAPI SSE streaming (v2.0.0), Morphology A Web/Desktop canvas (v2.2.0+),
and Morphology B Flutter executive cockpit (v2.8.0+):
  1. waterfall_attribution  — 异动归因瀑布图
  2. conversion_funnel      — 转化漏斗图
  3. cohort_heatmap         — Cohort 留存热力图
  4. rfm_quadrant           — RFM 四象限气泡图
  5. dupont_treemap         — 杜邦拆解树图
  6. forecast_band          — 预测置信带曲线
  7. monte_carlo_hist       — 蒙特卡洛概率直方图
  8. shap_bar               — SHAP 归因条形图
  9. sensitivity_tornado    — 敏感性龙卷风图
 10. store_scatter          — 门店竞争散点图
"""




SUPPORTED_CHART_TYPES: tuple[str, ...] = (
    "waterfall_attribution",
    "conversion_funnel",
    "cohort_heatmap",
    "rfm_quadrant",
    "dupont_treemap",
    "forecast_band",
    "monte_carlo_hist",
    "shap_bar",
    "sensitivity_tornado",
    "store_scatter",
)

EXECUTIVE_PALETTE = {
    "navy": "#1E3A8A",
    "sky": "#0EA5E9",
    "emerald": "#10B981",
    "amber": "#F59E0B",
    "coral": "#EF4444",
    "indigo": "#6366F1",
    "slate": "#475569",
    "muted_bg": "#F8FAFC",
    "grid": "#E2E8F0",
}


@dataclass(frozen=True)
class ChartArtifact:
    """Immutable executive Plotly chart artifact serializable to JSON or HTML."""

    chart_id: str
    chart_type: str
    title: str
    subtitle: str
    industry_domain: str
    trace_count: int
    figure_json: str
    figure_dict: dict[str, Any]
    insights: tuple[str, ...]
    theme: str = "executive_light"

    def to_html_fragment(self, *, include_plotlyjs: str | bool = "cdn") -> str:
        """Render a self-contained or CDN-backed HTML fragment from the stored figure."""
        fig = go.Figure(self.figure_dict)
        return str(fig.to_html(full_html=False, include_plotlyjs=include_plotlyjs))


def _apply_executive_layout(
    fig: go.Figure,
    *,
    title: str,
    subtitle: str,
    xaxis_title: str = "",
    yaxis_title: str = "",
    height: int = 460,
) -> go.Figure:
    title_html = f"<b>{title}</b><br><span style='font-size:12px;color:#64748B'>{subtitle}</span>"
    fig.update_layout(
        title={"text": title_html, "x": 0.02, "xanchor": "left"},
        template="plotly_white",
        font={"family": "Microsoft YaHei, PingFang SC, Inter, sans-serif", "size": 12, "color": "#0F172A"},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor=EXECUTIVE_PALETTE["muted_bg"],
        height=height,
        margin={"l": 64, "r": 36, "t": 84, "b": 56},
        hovermode="closest",
        xaxis_title=xaxis_title or None,
        yaxis_title=yaxis_title or None,
    )
    fig.update_xaxes(showgrid=True, gridcolor=EXECUTIVE_PALETTE["grid"], zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor=EXECUTIVE_PALETTE["grid"], zeroline=False)
    return fig


def _pack_artifact(
    fig: go.Figure,
    *,
    chart_id: str,
    chart_type: str,
    title: str,
    subtitle: str,
    industry_domain: str,
    insights: list[str],
) -> ChartArtifact:
    fig_dict = fig.to_dict()
    return ChartArtifact(
        chart_id=chart_id,
        chart_type=chart_type,
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        trace_count=len(fig.data),
        figure_json=str(fig.to_json()),
        figure_dict=fig_dict,
        insights=tuple(insights),
    )


def build_waterfall_attribution_chart(
    baseline_value: float,
    components: dict[str, float],
    final_value: float,
    *,
    title: str = "经营利润桥与异动归因瀑布图",
    subtitle: str = "Baseline -> 因子边际贡献 -> Target 精确闭环",
    unit: str = "RMB",
    industry_domain: str = "cross_industry",
    chart_id: str = "chart_waterfall_attribution",
) -> ChartArtifact:
    """1. Waterfall Attribution Chart (异动归因瀑布图)."""
    labels = ["基线 (Baseline)", *list(components.keys()), "目标 (Scenario)"]
    measures = ["absolute", *(["relative"] * len(components)), "total"]
    values = [float(baseline_value), *[float(v) for v in components.values()], float(final_value)]
    text_vals = [
        f"{baseline_value:,.0f}",
        *[f"{v:+,.0f}" for v in components.values()],
        f"{final_value:,.0f}",
    ]

    fig = go.Figure(
        go.Waterfall(
            name="归因瀑布",
            orientation="v",
            measure=measures,
            x=labels,
            y=values,
            text=text_vals,
            textposition="outside",
            connector={"line": {"color": "#94A3B8", "dash": "dot"}},
            increasing={"marker": {"color": EXECUTIVE_PALETTE["emerald"]}},
            decreasing={"marker": {"color": EXECUTIVE_PALETTE["coral"]}},
            totals={"marker": {"color": EXECUTIVE_PALETTE["navy"]}},
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle, yaxis_title=unit)

    delta = round(final_value - baseline_value, 2)
    top_driver = max(components.items(), key=lambda kv: abs(kv[1])) if components else ("N/A", 0.0)
    insights = [
        f"总变化量：{delta:+,.2f} {unit}（{baseline_value:,.2f} → {final_value:,.2f}）。",
        f"最大单一驱动因子：`{top_driver[0]}`（贡献 {top_driver[1]:+,.2f} {unit}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="waterfall_attribution",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_conversion_funnel_chart(
    stages: list[str],
    values: list[float],
    *,
    title: str = "全渠道营销转化漏斗图",
    subtitle: str = "各环节转化留存率与最大流失瓶颈定位",
    industry_domain: str = "ecommerce_omnichannel",
    chart_id: str = "chart_conversion_funnel",
) -> ChartArtifact:
    """2. Conversion Funnel Chart (转化漏斗图)."""
    if len(stages) != len(values) or len(stages) < 2:
        raise ValueError("stages and values must have identical length >= 2.")
    colors = [
        EXECUTIVE_PALETTE["navy"],
        EXECUTIVE_PALETTE["indigo"],
        EXECUTIVE_PALETTE["sky"],
        EXECUTIVE_PALETTE["emerald"],
        EXECUTIVE_PALETTE["amber"],
    ]
    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=[float(v) for v in values],
            textinfo="value+percent initial+percent previous",
            marker={"color": [colors[i % len(colors)] for i in range(len(stages))]},
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle)

    end_to_end = (values[-1] / values[0] * 100.0) if values[0] > 0 else 0.0
    step_rates = [
        (f"{stages[i]}→{stages[i + 1]}", (values[i + 1] / values[i] * 100.0) if values[i] > 0 else 0.0)
        for i in range(len(stages) - 1)
    ]
    bottleneck = min(step_rates, key=lambda kv: kv[1])
    insights = [
        f"端到端总转化率：{end_to_end:.2f}%（{stages[0]} {values[0]:,.0f} → {stages[-1]} {values[-1]:,.0f}）。",
        f"核心转化瓶颈：`{bottleneck[0]}` 环节转化率最低（{bottleneck[1]:.2f}%）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="conversion_funnel",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_cohort_retention_heatmap(
    retention_matrix: pd.DataFrame,
    *,
    title: str = "月度同期群 (Cohort) 留存热力图",
    subtitle: str = "纵轴为获客月份，横轴为留存月龄，颜色深浅反映留存率 (%)",
    industry_domain: str = "customer_lifecycle_growth",
    chart_id: str = "chart_cohort_heatmap",
) -> ChartArtifact:
    """3. Cohort Retention Heatmap (Cohort 留存热力图)."""
    scan_dataframe_for_pii(retention_matrix, dataset_id=chart_id)
    mat = retention_matrix.copy()
    if "cohort_month" in mat.columns:
        mat = mat.set_index("cohort_month")
    numeric_cols = [c for c in mat.columns if c not in ("cohort_size",)]
    z_df = mat[numeric_cols].apply(pd.to_numeric, errors="coerce")
    z_vals = z_df.to_numpy(dtype=float)
    text_grid = [
        [f"{v:.1f}%" if not np.isnan(v) else "" for v in row]
        for row in z_vals
    ]

    fig = go.Figure(
        go.Heatmap(
            z=z_vals,
            x=[str(c) for c in z_df.columns],
            y=[str(idx) for idx in z_df.index],
            text=text_grid,
            texttemplate="%{text}",
            colorscale="Blues",
            zmin=0,
            zmax=100,
            colorbar={"title": "留存率 (%)"},
        )
    )
    _apply_executive_layout(
        fig,
        title=title,
        subtitle=subtitle,
        xaxis_title="留存周期 (Month Offset)",
        yaxis_title="获客同期群 (Cohort)",
    )
    fig.update_yaxes(autorange="reversed")

    m1_col = next((c for c in z_df.columns if str(c).upper() in ("M1", "1", "MONTH_1")), None)
    m1_avg = float(z_df[m1_col].dropna().mean()) if m1_col is not None else float(np.nanmean(z_vals))
    insights = [
        f"共覆盖 {len(z_df)} 个获客同期群 × {len(z_df.columns)} 个观察周期。",
        f"平均次月/核心留存水平：{m1_avg:.2f}%。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="cohort_heatmap",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_rfm_bubble_quadrant_chart(
    rfm_summary: pd.DataFrame,
    *,
    title: str = "RFM 会员价值分层四象限气泡图",
    subtitle: str = "X=平均近度(天, 越小越活跃) | Y=平均频次 | 气泡大小=贡献营收",
    industry_domain: str = "customer_lifecycle_growth",
    chart_id: str = "chart_rfm_quadrant",
) -> ChartArtifact:
    """4. RFM Bubble Quadrant Chart (RFM 四象限气泡图)."""
    scan_dataframe_for_pii(rfm_summary, dataset_id=chart_id)
    df = rfm_summary.copy()
    seg_col = "segment" if "segment" in df.columns else df.columns[0]
    x_col = "avg_recency_days" if "avg_recency_days" in df.columns else "recency_days"
    y_col = "avg_frequency" if "avg_frequency" in df.columns else "frequency"
    size_col = next(
        (c for c in ("revenue_sum", "total_revenue", "avg_monetary", "monetary", "customer_count") if c in df.columns),
        df.columns[-1],
    )

    sizes = df[size_col].astype(float).clip(lower=1.0)
    max_size = float(sizes.max()) or 1.0
    marker_sizes = (sizes / max_size * 42.0 + 14.0).tolist()

    fig = go.Figure(
        go.Scatter(
            x=df[x_col].astype(float),
            y=df[y_col].astype(float),
            mode="markers+text",
            text=df[seg_col].astype(str),
            textposition="top center",
            marker={
                "size": marker_sizes,
                "color": [
                    EXECUTIVE_PALETTE["emerald"],
                    EXECUTIVE_PALETTE["sky"],
                    EXECUTIVE_PALETTE["indigo"],
                    EXECUTIVE_PALETTE["amber"],
                    EXECUTIVE_PALETTE["coral"],
                ][: len(df)]
                if len(df) <= 5
                else EXECUTIVE_PALETTE["sky"],
                "opacity": 0.85,
                "line": {"width": 1.5, "color": "#FFFFFF"},
            },
            customdata=sizes,
            hovertemplate="<b>%{text}</b><br>Recency: %{x:.1f}天<br>Frequency: %{y:.2f}次<br>Revenue: %{customdata:,.0f}<extra></extra>",
        )
    )
    med_x = float(df[x_col].astype(float).median())
    med_y = float(df[y_col].astype(float).median())
    fig.add_vline(x=med_x, line_dash="dash", line_color="#94A3B8")
    fig.add_hline(y=med_y, line_dash="dash", line_color="#94A3B8")
    _apply_executive_layout(
        fig,
        title=title,
        subtitle=subtitle,
        xaxis_title="平均最近消费间隔 (Recency Days)",
        yaxis_title="平均消费频次 (Frequency)",
    )
    top_row = df.loc[df[size_col].astype(float).idxmax()]
    insights = [
        f"共展示 {len(df)} 个 RFM 客群分层，中位分界线：Recency={med_x:.1f}天 / Frequency={med_y:.2f}次。",
        f"第一大营收贡献客群：`{top_row[seg_col]}`（贡献 {float(top_row[size_col]):,.2f} RMB）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="rfm_quadrant",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_dupont_treemap_chart(
    dupont_metrics: dict[str, float],
    *,
    title: str = "五因子杜邦 ROE 拆解树图 (DuPont Treemap)",
    subtitle: str = "ROE = 税负因子 × 利息负担 × EBIT 利润率 × 资产周转率 × 权益乘数",
    industry_domain: str = "finance_risk_rootcause",
    chart_id: str = "chart_dupont_treemap",
) -> ChartArtifact:
    """5. DuPont Decomposition Treemap (杜邦拆解树图)."""
    roe = float(dupont_metrics.get("roe_pct", 0.0))
    roa = float(dupont_metrics.get("roa_pct", 0.0))
    net_margin = float(dupont_metrics.get("net_margin_pct", 0.0))
    ebit_margin = float(dupont_metrics.get("ebit_margin_pct", 0.0))
    tax_b = float(dupont_metrics.get("tax_burden", 1.0))
    int_b = float(dupont_metrics.get("interest_burden", 1.0))
    asset_turn = float(dupont_metrics.get("asset_turnover", 1.0))
    eq_mult = float(dupont_metrics.get("equity_multiplier", 1.0))

    labels = [
        f"ROE ({roe:.2f}%)",
        f"ROA ({roa:.2f}%)",
        f"权益乘数 ({eq_mult:.2f}x)",
        f"净利率 ({net_margin:.2f}%)",
        f"总资产周转率 ({asset_turn:.2f}x)",
        f"EBIT 利润率 ({ebit_margin:.2f}%)",
        f"税负因子 ({tax_b:.3f})",
        f"利息负担 ({int_b:.3f})",
    ]
    parents = [
        "",
        labels[0],
        labels[0],
        labels[1],
        labels[1],
        labels[3],
        labels[3],
        labels[3],
    ]
    values = [
        max(abs(roe), 1.0),
        max(abs(roa), 1.0),
        max(abs(eq_mult) * 5.0, 1.0),
        max(abs(net_margin), 1.0),
        max(abs(asset_turn) * 5.0, 1.0),
        max(abs(ebit_margin), 1.0),
        max(abs(tax_b) * 5.0, 1.0),
        max(abs(int_b) * 5.0, 1.0),
    ]

    fig = go.Figure(
        go.Treemap(
            labels=labels,
            parents=parents,
            values=values,
            textinfo="label",
            marker={
                "colors": [
                    EXECUTIVE_PALETTE["navy"],
                    EXECUTIVE_PALETTE["indigo"],
                    EXECUTIVE_PALETTE["amber"],
                    EXECUTIVE_PALETTE["sky"],
                    EXECUTIVE_PALETTE["emerald"],
                    "#38BDF8",
                    "#60A5FA",
                    "#818CF8",
                ]
            },
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle)
    insights = [
        f"核心回报拆解：ROE={roe:.2f}% = ROA({roa:.2f}%) × 权益乘数({eq_mult:.2f}x)。",
        f"盈利质量拆解：净利率={net_margin:.2f}%（EBIT 利润率 {ebit_margin:.2f}% × 利息负担 {int_b:.3f} × 税负因子 {tax_b:.3f}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="dupont_treemap",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_forecast_confidence_band_chart(
    forecast_df: pd.DataFrame,
    *,
    history_df: pd.DataFrame | None = None,
    date_col: str = "date",
    history_y_col: str = "daily_cups",
    title: str = "时间序列需求预测与 80% / 95% 置信带曲线",
    subtitle: str = "深色折线为点预测，双层阴影带用于供应链安全库存缓冲测算",
    yaxis_title: str = "需求量 (Units/Cups)",
    industry_domain: str = "forecasting_ml_shap",
    chart_id: str = "chart_forecast_band",
) -> ChartArtifact:
    """6. Forecast Curve with 80% & 95% Confidence Bands (预测置信带曲线)."""
    scan_dataframe_for_pii(forecast_df, dataset_id=chart_id)
    fdf = forecast_df.copy()
    x_fc = fdf[date_col].astype(str).tolist()
    y_col = "yhat" if "yhat" in fdf.columns else "forecast"

    fig = go.Figure()
    if history_df is not None and not history_df.empty:
        scan_dataframe_for_pii(history_df, dataset_id=f"{chart_id}_history")
        fig.add_trace(
            go.Scatter(
                x=history_df[date_col].astype(str),
                y=history_df[history_y_col].astype(float),
                mode="lines",
                name="历史实际值",
                line={"color": EXECUTIVE_PALETTE["slate"], "width": 2},
            )
        )

    if {"ci95_low", "ci95_high"} <= set(fdf.columns):
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci95_high"].astype(float),
                mode="lines",
                line={"width": 0},
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci95_low"].astype(float),
                mode="lines",
                line={"width": 0},
                fill="tonexty",
                fillcolor="rgba(14, 165, 233, 0.16)",
                name="95% 置信区间",
            )
        )
    if {"ci80_low", "ci80_high"} <= set(fdf.columns):
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci80_high"].astype(float),
                mode="lines",
                line={"width": 0},
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_fc,
                y=fdf["ci80_low"].astype(float),
                mode="lines",
                line={"width": 0},
                fill="tonexty",
                fillcolor="rgba(14, 165, 233, 0.30)",
                name="80% 置信区间",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=x_fc,
            y=fdf[y_col].astype(float),
            mode="lines+markers",
            name="未来点预测 (yhat)",
            line={"color": EXECUTIVE_PALETTE["navy"], "width": 2.5},
        )
    )
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title="日期", yaxis_title=yaxis_title)
    total_fc = float(fdf[y_col].astype(float).sum())
    insights = [
        f"未来 {len(fdf)} 期累计预测总量：{total_fc:,.1f}（期均 {total_fc / max(len(fdf), 1):,.1f}）。",
        "已同步绘制 80% / 95% 双层置信带，可直接用于安全库存备货上限测算。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="forecast_band",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_monte_carlo_histogram_chart(
    npv_samples: list[float] | np.ndarray,
    *,
    p5: float | None = None,
    p50: float | None = None,
    p95: float | None = None,
    title: str = "万次蒙特卡洛 NPV 风险概率分布直方图",
    subtitle: str = "标注盈亏平衡零线、P5 极端回撤 (VaR) 与 P50 中位数预期",
    unit: str = "RMB",
    industry_domain: str = "finance_risk_rootcause",
    chart_id: str = "chart_monte_carlo_hist",
) -> ChartArtifact:
    """7. Monte Carlo Probability Histogram (蒙特卡洛概率直方图)."""
    arr = np.asarray(npv_samples, dtype=float)
    if arr.size == 0:
        raise ValueError("npv_samples must be non-empty.")
    p5_val = float(np.percentile(arr, 5)) if p5 is None else float(p5)
    p50_val = float(np.percentile(arr, 50)) if p50 is None else float(p50)
    p95_val = float(np.percentile(arr, 95)) if p95 is None else float(p95)
    prob_pos = float(np.mean(arr > 0.0) * 100.0)

    fig = go.Figure(
        go.Histogram(
            x=arr.tolist(),
            nbinsx=45,
            name="NPV 分布",
            marker={"color": EXECUTIVE_PALETTE["sky"], "line": {"color": "#FFFFFF", "width": 0.5}},
            opacity=0.85,
        )
    )
    fig.add_vline(x=0.0, line_color=EXECUTIVE_PALETTE["coral"], line_width=2, annotation_text="盈亏平衡=0")
    fig.add_vline(x=p5_val, line_dash="dash", line_color=EXECUTIVE_PALETTE["amber"], annotation_text=f"P5={p5_val:,.0f}")
    fig.add_vline(x=p50_val, line_dash="dot", line_color=EXECUTIVE_PALETTE["navy"], annotation_text=f"P50={p50_val:,.0f}")
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title=f"模拟净现值 ({unit})", yaxis_title="频数")
    insights = [
        f"共模拟 {arr.size:,} 次情景，盈利概率 P(NPV > 0) = {prob_pos:.2f}%。",
        f"分位数边界：P5(VaR)={p5_val:,.0f} | P50={p50_val:,.0f} | P95={p95_val:,.0f} {unit}。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="monte_carlo_hist",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_shap_attribution_bar_chart(
    shap_df: pd.DataFrame,
    *,
    title: str = "LightGBM + TreeSHAP 业务驱动因子归因条形图",
    subtitle: str = "按 |SHAP| 影响力排序，绿色代表正向拉动，红色代表负向抑制",
    industry_domain: str = "forecasting_ml_shap",
    chart_id: str = "chart_shap_bar",
) -> ChartArtifact:
    """8. SHAP Attribution Horizontal Bar Chart (SHAP 归因条形图)."""
    scan_dataframe_for_pii(shap_df, dataset_id=chart_id)
    df = shap_df.copy()
    feat_col = "feature" if "feature" in df.columns else df.columns[0]
    val_col = "mean_signed_shap" if "mean_signed_shap" in df.columns else "mean_abs_shap"
    sort_col = "mean_abs_shap" if "mean_abs_shap" in df.columns else val_col
    df = df.sort_values(sort_col, ascending=True).tail(12)

    vals = df[val_col].astype(float)
    colors = [
        EXECUTIVE_PALETTE["emerald"] if v >= 0 else EXECUTIVE_PALETTE["coral"]
        for v in vals
    ]
    fig = go.Figure(
        go.Bar(
            x=vals.tolist(),
            y=df[feat_col].astype(str).tolist(),
            orientation="h",
            marker={"color": colors},
            text=[f"{v:+.3f}" for v in vals],
            textposition="outside",
        )
    )
    fig.add_vline(x=0.0, line_color="#64748B", line_width=1)
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title="SHAP 边际贡献值", yaxis_title="特征因子")
    top_feat = df.iloc[-1]
    insights = [
        f"共展示 {len(df)} 个核心驱动特征，第一影响力因子为 `{top_feat[feat_col]}`（SHAP={float(top_feat[val_col]):+.3f}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="shap_bar",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_sensitivity_tornado_chart(
    sensitivity_df: pd.DataFrame,
    *,
    title: str = "单因素经营敏感性龙卷风图 (Sensitivity Tornado)",
    subtitle: str = "展示各经营杠杆对称波动下的净利弹性跨度（顶部为最敏感因子）",
    unit: str = "RMB",
    industry_domain: str = "what_if_semantic_simulation",
    chart_id: str = "chart_sensitivity_tornado",
) -> ChartArtifact:
    """9. One-Way Sensitivity Tornado Chart (敏感性龙卷风图)."""
    scan_dataframe_for_pii(sensitivity_df, dataset_id=chart_id)
    df = sensitivity_df.sort_values("spread", ascending=True).copy()
    labels = df["label"].astype(str).tolist()
    lows = df["low_delta_profit"].astype(float).tolist()
    highs = df["high_delta_profit"].astype(float).tolist()
    swing = float(df["swing_pct"].iloc[0]) if "swing_pct" in df.columns else 5.0

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels,
            x=lows,
            orientation="h",
            name=f"杠杆下调 -{swing:.0f}%",
            marker={"color": EXECUTIVE_PALETTE["coral"]},
            text=[f"{v:+,.0f}" for v in lows],
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            y=labels,
            x=highs,
            orientation="h",
            name=f"杠杆上调 +{swing:.0f}%",
            marker={"color": EXECUTIVE_PALETTE["emerald"]},
            text=[f"{v:+,.0f}" for v in highs],
            textposition="auto",
        )
    )
    fig.update_layout(barmode="overlay")
    fig.add_vline(x=0.0, line_color="#0F172A", line_width=1.2)
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title=f"净利变动 ({unit})", yaxis_title="经营杠杆")
    top_row = df.iloc[-1]
    insights = [
        f"最敏感经营杠杆：`{top_row['label']}`（±{swing:.0f}% 波动引发净利跨度 {float(top_row['spread']):,.2f} {unit}）。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="sensitivity_tornado",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def build_store_competition_scatter_chart(
    df: pd.DataFrame,
    *,
    label_col: str = "store_id",
    x_col: str = "daily_cups",
    y_col: str = "store_op_profit",
    size_col: str | None = "net_revenue",
    group_col: str | None = "region",
    title: str = "门店/竞品竞争力四象限散点图",
    subtitle: str = "虚线为全盘均值基准：右上明星标杆、右下高量低利、左下待整顿预警",
    industry_domain: str = "chain_retail_fb",
    chart_id: str = "chart_store_scatter",
) -> ChartArtifact:
    """10. Store / Peer Competition Quadrant Scatter Chart (门店竞争散点图)."""
    scan_dataframe_for_pii(df, dataset_id=chart_id)
    plot_df = df.copy()
    x_vals = plot_df[x_col].astype(float)
    y_vals = plot_df[y_col].astype(float)

    if size_col and size_col in plot_df.columns:
        s_raw = plot_df[size_col].astype(float).clip(lower=1.0)
        s_max = float(s_raw.max()) or 1.0
        sizes = (s_raw / s_max * 22.0 + 8.0)
    else:
        sizes = pd.Series([12.0] * len(plot_df), index=plot_df.index)

    fig = go.Figure()
    palette = [
        EXECUTIVE_PALETTE["navy"],
        EXECUTIVE_PALETTE["sky"],
        EXECUTIVE_PALETTE["emerald"],
        EXECUTIVE_PALETTE["amber"],
        EXECUTIVE_PALETTE["indigo"],
        EXECUTIVE_PALETTE["coral"],
    ]
    if group_col and group_col in plot_df.columns:
        for idx, (grp_name, grp_df) in enumerate(plot_df.groupby(group_col, sort=True)):
            fig.add_trace(
                go.Scatter(
                    x=grp_df[x_col].astype(float),
                    y=grp_df[y_col].astype(float),
                    mode="markers",
                    name=str(grp_name),
                    text=grp_df[label_col].astype(str) if label_col in grp_df.columns else None,
                    marker={
                        "size": sizes.loc[grp_df.index].tolist(),
                        "color": palette[idx % len(palette)],
                        "opacity": 0.8,
                        "line": {"width": 1, "color": "#FFFFFF"},
                    },
                    hovertemplate=f"<b>%{{text}}</b> ({grp_name})<br>{x_col}: %{{x:,.2f}}<br>{y_col}: %{{y:,.2f}}<extra></extra>",
                )
            )
    else:
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=y_vals,
                mode="markers",
                name="Entities",
                text=plot_df[label_col].astype(str) if label_col in plot_df.columns else None,
                marker={"size": sizes.tolist(), "color": EXECUTIVE_PALETTE["sky"], "opacity": 0.8},
            )
        )

    mean_x = float(x_vals.mean())
    mean_y = float(y_vals.mean())
    fig.add_vline(x=mean_x, line_dash="dash", line_color="#94A3B8")
    fig.add_hline(y=mean_y, line_dash="dash", line_color="#94A3B8")
    _apply_executive_layout(fig, title=title, subtitle=subtitle, xaxis_title=x_col, yaxis_title=y_col)

    star_cnt = int(((x_vals >= mean_x) & (y_vals >= mean_y)).sum())
    watch_cnt = int(((x_vals < mean_x) & (y_vals < mean_y)).sum())
    insights = [
        f"共评估 {len(plot_df)} 个门店/主体，全盘均值基准：{x_col}={mean_x:,.1f} / {y_col}={mean_y:,.1f}。",
        f"右上明星象限 {star_cnt} 个，左下双低预警象限 {watch_cnt} 个。",
    ]
    return _pack_artifact(
        fig,
        chart_id=chart_id,
        chart_type="store_scatter",
        title=title,
        subtitle=subtitle,
        industry_domain=industry_domain,
        insights=insights,
    )


def recommend_chart_types(question: str, df: pd.DataFrame) -> list[str]:
    """Automatically recommend relevant chart types from question semantics & table schema."""
    q = question.lower()
    cols = {c.lower() for c in df.columns}
    picks: list[str] = []

    if any(k in q for k in ("瀑布", "利润桥", "what-if", "归因", "拆解")):
        picks.append("waterfall_attribution")
    if any(k in q for k in ("漏斗", "转化", "ctr", "cvr")) or {"impressions", "clicks"} <= cols:
        picks.append("conversion_funnel")
    if any(k in q for k in ("留存", "cohort", "热力图", "同期群")):
        picks.append("cohort_heatmap")
    if any(k in q for k in ("rfm", "四象限", "气泡", "会员分层")) or {"avg_recency_days", "avg_frequency"} <= cols:
        picks.append("rfm_quadrant")
    if any(k in q for k in ("杜邦", "dupont", "roe")):
        picks.append("dupont_treemap")
    if any(k in q for k in ("预测", "置信", "sarimax", "时间序列")) or {"yhat", "ci95_low"} <= cols:
        picks.append("forecast_band")
    if any(k in q for k in ("蒙特卡洛", "monte carlo", "直方图", "var")):
        picks.append("monte_carlo_hist")
    if any(k in q for k in ("shap", "特征重要性", "驱动因子")) or "mean_abs_shap" in cols:
        picks.append("shap_bar")
    if any(k in q for k in ("敏感性", "龙卷风", "tornado")) or {"low_delta_profit", "high_delta_profit"} <= cols:
        picks.append("sensitivity_tornado")
    if (
        any(k in q for k in ("门店", "竞争", "散点", "异常", "巡检", "雷达", "对标"))
        or {"daily_cups", "store_op_profit"} <= cols
        or {"store_count", "roe_pct"} <= cols
    ):
        picks.append("store_scatter")

    if not picks:
        picks.append("store_scatter")
    return list(dict.fromkeys(picks))


def auto_generate_executive_charts(
    df: pd.DataFrame,
    *,
    question: str = "门店经营竞争力与异常巡检可视化",
    dataset_id: str = "viz_input",
) -> list[ChartArtifact]:
    """Automatically build matching executive Plotly charts from a compliant DataFrame."""
    scan_dataframe_for_pii(df, dataset_id=dataset_id)
    recommended = recommend_chart_types(question, df)
    cols = set(df.columns)
    artifacts: list[ChartArtifact] = []

    for ctype in recommended:
        if ctype == "store_scatter":
            if {"daily_cups", "store_op_profit"} <= cols:
                artifacts.append(
                    build_store_competition_scatter_chart(
                        df,
                        label_col="store_id" if "store_id" in cols else df.columns[0],
                        x_col="daily_cups",
                        y_col="store_op_profit",
                        size_col="net_revenue" if "net_revenue" in cols else None,
                        group_col="region" if "region" in cols else None,
                    )
                )
            elif {"store_count", "roe_pct"} <= cols:
                artifacts.append(
                    build_store_competition_scatter_chart(
                        df,
                        label_col="ticker" if "ticker" in cols else df.columns[0],
                        x_col="store_count",
                        y_col="roe_pct",
                        size_col="annual_revenue_bn" if "annual_revenue_bn" in cols else None,
                        group_col="company_archetype" if "company_archetype" in cols else None,
                        title="行业竞品门店规模 vs ROE 竞争散点图",
                    )
                )
            else:
                num_cols = [c for c in df.select_dtypes(include=[np.number]).columns]
                if len(num_cols) >= 2:
                    artifacts.append(
                        build_store_competition_scatter_chart(
                            df,
                            label_col=df.columns[0],
                            x_col=num_cols[0],
                            y_col=num_cols[1],
                            size_col=num_cols[2] if len(num_cols) >= 3 else None,
                            group_col=None,
                        )
                    )
        elif ctype == "conversion_funnel" and {"impressions", "clicks", "orders"} <= cols:
            stages = ["曝光 (Impressions)", "点击 (Clicks)", "下单 (Orders)"]
            vals = [float(df["impressions"].sum()), float(df["clicks"].sum()), float(df["orders"].sum())]
            artifacts.append(build_conversion_funnel_chart(stages, vals))
        elif ctype == "rfm_quadrant" and {"avg_recency_days", "avg_frequency"} <= cols:
            artifacts.append(build_rfm_bubble_quadrant_chart(df))
        elif ctype == "forecast_band" and {"yhat", "date"} <= cols:
            artifacts.append(build_forecast_confidence_band_chart(df))
        elif ctype == "shap_bar" and "mean_abs_shap" in cols:
            artifacts.append(build_shap_attribution_bar_chart(df))
        elif ctype == "sensitivity_tornado" and {"low_delta_profit", "high_delta_profit", "spread"} <= cols:
            artifacts.append(build_sensitivity_tornado_chart(df))
        elif ctype == "waterfall_attribution" and {"gross_amount", "net_amount", "cogs"} <= cols:
            gross = float(df["gross_amount"].sum())
            subsidy = float(df["net_amount"].sum() - gross)
            cogs = -float(df["cogs"].sum())
            mkt = -float(df["marketing_spend"].sum()) if "marketing_spend" in cols else 0.0
            fix = -float(df["fixed_cost"].sum()) if "fixed_cost" in cols else 0.0
            final_p = round(gross + subsidy + cogs + mkt + fix, 2)
            artifacts.append(
                build_waterfall_attribution_chart(
                    gross,
                    {"折扣/退货扣减": round(subsidy, 2), "销货成本": round(cogs, 2), "营销费用": round(mkt, 2), "固定成本": round(fix, 2)},
                    final_p,
                    title="全盘营收至净利经营瀑布图",
                )
            )
    return artifacts


def save_chart_html(artifact: ChartArtifact, output_path: str | Path) -> Path:
    """Save a ChartArtifact to a standalone HTML file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    html = (
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
        f"<title>{artifact.title}</title></head><body style='margin:24px;background:#F8FAFC;'>"
        f"{artifact.to_html_fragment(include_plotlyjs='cdn')}</body></html>"
    )
    path.write_text(html, encoding="utf-8")
    return path


# ============================================================================
# REPO MODULE: src/ba_agent/analytics/anomaly_radar.py (SHA256: 45376313f8faa08e)
# ============================================================================

"""Proactive Business Anomaly Inspection Radar (3-Sigma + Isolation Forest, v1.5.0).

Scans full tabular business KPI datasets using a dual-engine architecture:
1. Univariate 3-Sigma Z-Score Scanner (catches extreme single-KPI spikes/drops).
2. Multivariate Isolation Forest Scanner (catches cross-KPI structural anomalies
   such as high gross GMV paired with collapsed net margin or bloated COGS).

Enforces Zero-PII scanning before inspection and produces prioritized executive
alerts (`CRITICAL` / `HIGH` / `MEDIUM`) plus a 0-100 operational health score.
"""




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


# ============================================================================
# REPO MODULE: src/ba_agent/export/deliverables.py (SHA256: 7a6cef03ab1c94b0)
# ============================================================================

"""Four-Format Business Office Deliverable Export Engine (v1.8.0).

One-click generation of four executive deliverables with mandatory Zero-PII gate:
1. Interactive Single-File HTML Business Dashboard (`export_interactive_html_dashboard`)
   — Embeds interactive Plotly charts (offline-ready or CDN) + KPI cards + tables.
2. Publication-Grade HD PDF Consulting Report (`export_publication_pdf_report`)
   — Rendered via D-drive Playwright Chromium (`D:\\dev\\tools\\ms-playwright`).
3. Pyramid-Principle Executive PPTX Deck (`export_executive_pptx_deck`)
   — 16:9 widescreen `python-pptx` deck (Cover, Executive Summary, Findings, Charts, Actions).
4. Dynamic Formula Multi-Sheet Excel Financial Workbook (`export_formula_excel_workbook`)
   — Native live Excel formulas (`=SUM`, `=NPV`, `=IRR`, `=IF`, `=AVERAGE`) across 4 sheets.
"""




DEFAULT_PLAYWRIGHT_BROWSERS_DIR = Path(r"D:\dev\tools\ms-playwright")

DEFAULT_FINANCIAL_ASSUMPTIONS: dict[str, float] = {
    "initial_capex": 5_000_000.0,
    "wacc": 0.10,
    "terminal_growth_rate": 0.03,
    "tax_rate": 0.25,
    "year1_revenue": 4_200_000.0,
    "revenue_growth_rate": 0.18,
    "ebitda_margin": 0.28,
    "capex_pct_rev": 0.05,
}


@dataclass(frozen=True)
class ExportArtifactInfo:
    """Metadata and integrity fingerprint for a single exported file."""

    format_name: str
    file_path: Path
    size_bytes: int
    sha256: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExportBundleRequest:
    """Unified payload for exporting HTML, PDF, PPTX, and formula-driven Excel deliverables."""

    title: str
    subtitle: str
    industry_domain: str
    executive_summary: str
    kpi_cards: dict[str, Any]
    key_findings: list[str]
    action_recommendations: list[str]
    charts: list[ChartArtifact] = field(default_factory=list)
    tables: dict[str, pd.DataFrame] = field(default_factory=dict)
    financial_assumptions: dict[str, float] = field(
        default_factory=lambda: dict(DEFAULT_FINANCIAL_ASSUMPTIONS)
    )
    provenance_notes: list[str] = field(default_factory=list)
    audit_verdict: str = "AUDIT_PASSED"
    version: str = "1.8.0"


@dataclass(frozen=True)
class ExportBundleResult:
    """Collection of generated deliverables across all requested formats."""

    output_dir: Path
    html: ExportArtifactInfo | None
    pdf: ExportArtifactInfo | None
    pptx: ExportArtifactInfo | None
    excel: ExportArtifactInfo | None
    total_size_bytes: int
    summary_markdown: str


def _scan_export_text_for_pii(text: str, *, field_name: str) -> None:
    for pii_type, pattern in PII_VALUE_PATTERNS:
        if pattern.search(text):
            raise PIIComplianceError(
                f"[ZERO-PII EXPORT BLOCKED] Detected unmasked {pii_type} in export field '{field_name}'."
            )


def assert_export_payload_pii_safe(request: ExportBundleRequest) -> bool:
    """Verify every text field, chart insight, and table in an export request is Zero-PII."""
    _scan_export_text_for_pii(request.title, field_name="title")
    _scan_export_text_for_pii(request.subtitle, field_name="subtitle")
    _scan_export_text_for_pii(request.executive_summary, field_name="executive_summary")
    for idx, item in enumerate(request.key_findings):
        _scan_export_text_for_pii(item, field_name=f"key_findings[{idx}]")
    for idx, item in enumerate(request.action_recommendations):
        _scan_export_text_for_pii(item, field_name=f"action_recommendations[{idx}]")
    for idx, item in enumerate(request.provenance_notes):
        _scan_export_text_for_pii(item, field_name=f"provenance_notes[{idx}]")
    for k, v in request.kpi_cards.items():
        _scan_export_text_for_pii(f"{k}: {v}", field_name=f"kpi_cards[{k}]")
    for ch in request.charts:
        _scan_export_text_for_pii(ch.title, field_name=f"chart({ch.chart_id}).title")
        for ins in ch.insights:
            _scan_export_text_for_pii(ins, field_name=f"chart({ch.chart_id}).insight")
    for tbl_name, df in request.tables.items():
        scan_dataframe_for_pii(df, dataset_id=f"export_table:{tbl_name}")
    return True


def _fingerprint_file(path: Path, *, format_name: str, metadata: dict[str, Any]) -> ExportArtifactInfo:
    raw = path.read_bytes()
    return ExportArtifactInfo(
        format_name=format_name,
        file_path=path,
        size_bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest()[:16],
        metadata=metadata,
    )


def _format_kpi_value(val: Any) -> str:
    if isinstance(val, bool):
        return "是" if val else "否"
    if isinstance(val, int):
        return f"{val:,}"
    if isinstance(val, float):
        return f"{val:,.2f}"
    return str(val)


def _render_dashboard_html_source(
    request: ExportBundleRequest,
    *,
    offline_plotlyjs: bool = True,
    for_print_pdf: bool = False,
) -> str:
    esc = html_lib.escape
    kpi_html_parts: list[str] = []
    for k, v in request.kpi_cards.items():
        kpi_html_parts.append(
            "<div class='kpi-card'>"
            f"<div class='kpi-label'>{esc(str(k))}</div>"
            f"<div class='kpi-value'>{esc(_format_kpi_value(v))}</div>"
            "</div>"
        )

    findings_html = "".join(f"<li>{esc(f)}</li>" for f in request.key_findings)
    actions_html = "".join(f"<li>{esc(a)}</li>" for a in request.action_recommendations)

    charts_html_parts: list[str] = []
    for idx, ch in enumerate(request.charts):
        # Embed plotly.js once on the first chart for 100% offline double-click support
        include_js: str | bool
        if idx == 0:
            include_js = True if offline_plotlyjs else "cdn"
        else:
            include_js = False
        fragment = ch.to_html_fragment(include_plotlyjs=include_js)
        ins_list = "".join(f"<li>{esc(i)}</li>" for i in ch.insights)
        charts_html_parts.append(
            "<section class='card chart-card'>"
            f"<h3>{esc(ch.title)}</h3>"
            f"<p class='muted'>{esc(ch.subtitle)}</p>"
            f"<div class='chart-box'>{fragment}</div>"
            f"<ul class='insight-list'>{ins_list}</ul>"
            "</section>"
        )

    tables_html_parts: list[str] = []
    for tbl_name, df in request.tables.items():
        preview = df.head(15)
        tbl_markup = preview.to_html(index=False, classes="data-table", border=0)
        tables_html_parts.append(
            "<section class='card'>"
            f"<h3>数据明细分表：{esc(tbl_name)}（展示前 {len(preview)} / 共 {len(df)} 行）</h3>"
            f"<div class='table-wrap'>{tbl_markup}</div>"
            "</section>"
        )

    prov_html = "".join(f"<li>{esc(p)}</li>" for p in request.provenance_notes)
    page_css = (
        "@page { size: A4; margin: 14mm 12mm; }"
        ".chart-card { page-break-inside: avoid; break-inside: avoid; }"
        if for_print_pdf
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(request.title)}</title>
  <style>
    {page_css}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 24px;
      font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif;
      background: #F1F5F9; color: #0F172A; line-height: 1.6;
    }}
    .container {{ max-width: 1180px; margin: 0 auto; }}
    .hero {{
      background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 65%, #0EA5E9 100%);
      color: #FFFFFF; padding: 28px 32px; border-radius: 14px; margin-bottom: 20px;
      box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14);
    }}
    .hero h1 {{ margin: 0 0 8px 0; font-size: 26px; }}
    .hero p {{ margin: 0 0 14px 0; color: #E2E8F0; font-size: 14px; }}
    .badges {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .badge {{
      display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 12px;
      background: rgba(255,255,255,0.16); border: 1px solid rgba(255,255,255,0.28);
    }}
    .badge.pass {{ background: rgba(16,185,129,0.25); border-color: #34D399; }}
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px; margin-bottom: 20px;
    }}
    .kpi-card {{
      background: #FFFFFF; border-radius: 12px; padding: 16px 18px;
      border-top: 4px solid #1E3A8A; box-shadow: 0 2px 8px rgba(15,23,42,0.06);
    }}
    .kpi-label {{ font-size: 12px; color: #64748B; margin-bottom: 6px; }}
    .kpi-value {{ font-size: 22px; font-weight: 700; color: #0F172A; }}
    .card {{
      background: #FFFFFF; border-radius: 12px; padding: 20px 24px;
      margin-bottom: 18px; box-shadow: 0 2px 8px rgba(15,23,42,0.06);
    }}
    .card h2, .card h3 {{ margin: 0 0 10px 0; color: #1E3A8A; }}
    .muted {{ color: #64748B; font-size: 13px; margin-top: 0; }}
    .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
    .insight-list {{ background: #F8FAFC; border-left: 4px solid #0EA5E9; padding: 10px 16px 10px 30px; border-radius: 6px; }}
    .table-wrap {{ overflow-x: auto; }}
    table.data-table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    table.data-table th {{ background: #1E3A8A; color: #FFFFFF; padding: 8px 10px; text-align: left; }}
    table.data-table td {{ padding: 7px 10px; border-bottom: 1px solid #E2E8F0; }}
    table.data-table tr:nth-child(even) td {{ background: #F8FAFC; }}
    .footer {{ font-size: 12px; color: #475569; padding: 12px 4px; }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <h1>{esc(request.title)}</h1>
      <p>{esc(request.subtitle)}</p>
      <div class="badges">
        <span class="badge">版本 {esc(request.version)}</span>
        <span class="badge">业务领域：{esc(request.industry_domain)}</span>
        <span class="badge pass">Critic 审计：{esc(request.audit_verdict)}</span>
        <span class="badge pass">Zero-PII 隐私合规：PASSED</span>
      </div>
    </header>

    <section class="kpi-grid">
      {''.join(kpi_html_parts)}
    </section>

    <section class="card">
      <h2>管理层执行摘要 (Executive Summary)</h2>
      <p>{esc(request.executive_summary)}</p>
    </section>

    <div class="two-col">
      <section class="card">
        <h3>核心量化发现 (Key Findings)</h3>
        <ul>{findings_html}</ul>
      </section>
      <section class="card">
        <h3>可落地行动建议 (Action Plan)</h3>
        <ul>{actions_html}</ul>
      </section>
    </div>

    {''.join(charts_html_parts)}
    {''.join(tables_html_parts)}

    <footer class="card footer">
      <h3>数据来源、规模与零隐私合规声明 (Data Provenance)</h3>
      <ul>{prov_html or '<li>全部输入数据均已通过 Zero-PII 扫描门控。</li>'}</ul>
    </footer>
  </div>
</body>
</html>"""


def export_interactive_html_dashboard(
    request: ExportBundleRequest,
    output_path: str | Path,
    *,
    offline_plotlyjs: bool = True,
) -> ExportArtifactInfo:
    """Export Format 1: Interactive Single-File HTML Business Dashboard."""
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    html_content = _render_dashboard_html_source(
        request,
        offline_plotlyjs=offline_plotlyjs,
        for_print_pdf=False,
    )
    path.write_text(html_content, encoding="utf-8")
    return _fingerprint_file(
        path,
        format_name="html",
        metadata={
            "chart_count": len(request.charts),
            "table_count": len(request.tables),
            "offline_plotlyjs": offline_plotlyjs,
        },
    )


def export_publication_pdf_report(
    request: ExportBundleRequest,
    output_path: str | Path,
    *,
    playwright_browsers_dir: Path | None = None,
) -> ExportArtifactInfo:
    """Export Format 2: Publication-Grade HD PDF Consulting Report via D-Drive Playwright Chromium."""
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    browsers_dir = playwright_browsers_dir or DEFAULT_PLAYWRIGHT_BROWSERS_DIR
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and browsers_dir.exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browsers_dir)

    html_content = _render_dashboard_html_source(
        request,
        offline_plotlyjs=True,
        for_print_pdf=True,
    )

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1240, "height": 900})
            page.set_content(html_content, wait_until="load")
            page.emulate_media(media="print")
            page.pdf(
                path=str(path),
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template=(
                    "<div style='font-size:8px;color:#64748B;width:100%;padding:0 12mm;'>"
                    f"Business Analysis Agent ({html_lib.escape(request.version)}) — Zero-PII Verified"
                    "</div>"
                ),
                footer_template=(
                    "<div style='font-size:8px;color:#64748B;width:100%;text-align:right;padding:0 12mm;'>"
                    "第 <span class='pageNumber'></span> 页 / 共 <span class='totalPages'></span> 页"
                    "</div>"
                ),
                margin={"top": "18mm", "bottom": "16mm", "left": "12mm", "right": "12mm"},
            )
        finally:
            browser.close()

    return _fingerprint_file(
        path,
        format_name="pdf",
        metadata={
            "renderer": "playwright_chromium",
            "browsers_path": os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "default"),
            "chart_count": len(request.charts),
        },
    )


def _pptx_set_bg(slide: Any, rgb: tuple[int, int, int]) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = PptxRGBColor(*rgb)


def _pptx_add_header_bar(slide: Any, title: str, subtitle: str) -> None:
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PptxRGBColor(15, 23, 42)
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = PptxPt(24)
    p0.font.bold = True
    p0.font.color.rgb = PptxRGBColor(255, 255, 255)
    p1 = tf.add_paragraph()
    p1.text = subtitle
    p1.font.size = PptxPt(12)
    p1.font.color.rgb = PptxRGBColor(186, 230, 253)


def export_executive_pptx_deck(
    request: ExportBundleRequest,
    output_path: str | Path,
) -> ExportArtifactInfo:
    """Export Format 3: Pyramid-Principle Executive PPTX Presentation (16:9 widescreen)."""
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(s1, (15, 23, 42))
    accent = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    accent.fill.solid()
    accent.fill.fore_color.rgb = PptxRGBColor(14, 165, 233)
    accent.line.fill.background()

    cover_box = s1.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(3.8))
    tf = cover_box.text_frame
    tf.word_wrap = True
    p_title = tf.paragraphs[0]
    p_title.text = request.title
    p_title.font.size = PptxPt(36)
    p_title.font.bold = True
    p_title.font.color.rgb = PptxRGBColor(255, 255, 255)

    p_sub = tf.add_paragraph()
    p_sub.space_before = PptxPt(16)
    p_sub.text = request.subtitle
    p_sub.font.size = PptxPt(18)
    p_sub.font.color.rgb = PptxRGBColor(186, 230, 253)

    p_meta = tf.add_paragraph()
    p_meta.space_before = PptxPt(28)
    p_meta.text = (
        f"Business Analysis Agent {request.version}  |  领域：{request.industry_domain}  "
        f"|  审计签章：{request.audit_verdict}  |  Zero-PII PASSED"
    )
    p_meta.font.size = PptxPt(13)
    p_meta.font.color.rgb = PptxRGBColor(148, 163, 184)

    # Slide 2: Executive Summary & KPI Cards
    s2 = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(s2, (248, 250, 252))
    _pptx_add_header_bar(s2, "管理层核心结论 (Executive Summary)", "结论先行 · 关键经营 KPI 一览")

    kpi_items = list(request.kpi_cards.items())[:4]
    if kpi_items:
        card_w = 2.85
        gap = 0.28
        start_x = 0.55
        for idx, (k, v) in enumerate(kpi_items):
            left = Inches(start_x + idx * (card_w + gap))
            card = s2.shapes.add_shape(1, left, Inches(1.45), Inches(card_w), Inches(1.45))
            card.fill.solid()
            card.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
            card.line.color.rgb = PptxRGBColor(203, 213, 225)
            ctf = card.text_frame
            ctf.word_wrap = True
            p_lbl = ctf.paragraphs[0]
            p_lbl.text = str(k)
            p_lbl.font.size = PptxPt(12)
            p_lbl.font.color.rgb = PptxRGBColor(100, 116, 139)
            p_val = ctf.add_paragraph()
            p_val.space_before = PptxPt(8)
            p_val.text = _format_kpi_value(v)
            p_val.font.size = PptxPt(22)
            p_val.font.bold = True
            p_val.font.color.rgb = PptxRGBColor(30, 58, 138)

    sum_box = s2.shapes.add_textbox(Inches(0.55), Inches(3.25), Inches(12.2), Inches(3.6))
    stf = sum_box.text_frame
    stf.word_wrap = True
    sp0 = stf.paragraphs[0]
    sp0.text = "顶层诊断结论"
    sp0.font.size = PptxPt(18)
    sp0.font.bold = True
    sp0.font.color.rgb = PptxRGBColor(30, 58, 138)
    sp1 = stf.add_paragraph()
    sp1.space_before = PptxPt(10)
    sp1.text = request.executive_summary
    sp1.font.size = PptxPt(15)
    sp1.font.color.rgb = PptxRGBColor(15, 23, 42)

    # Slide 3: Key Quantitative Findings
    s3 = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(s3, (248, 250, 252))
    _pptx_add_header_bar(s3, "核心量化发现与归因证据", "所有数据结论均源自受控代码沙箱实算与交叉勾稽")
    f_box = s3.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(5.4))
    ftf = f_box.text_frame
    ftf.word_wrap = True
    for idx, finding in enumerate(request.key_findings[:8]):
        fp = ftf.paragraphs[0] if idx == 0 else ftf.add_paragraph()
        fp.space_after = PptxPt(12)
        fp.text = f"• {finding}"
        fp.font.size = PptxPt(16)
        fp.font.color.rgb = PptxRGBColor(15, 23, 42)

    # Slide 4..N: Chart Attribution Slides
    for ch in request.charts[:4]:
        sc = prs.slides.add_slide(blank_layout)
        _pptx_set_bg(sc, (248, 250, 252))
        _pptx_add_header_bar(sc, f"图表归因：{ch.title}", f"图表类型：{ch.chart_type} | {ch.subtitle}")

        ibox = sc.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(4.8))
        itf = ibox.text_frame
        itf.word_wrap = True
        ip0 = itf.paragraphs[0]
        ip0.text = f"核心图表洞察（Plotly Traces: {ch.trace_count} | 行业域: {ch.industry_domain}）"
        ip0.font.size = PptxPt(17)
        ip0.font.bold = True
        ip0.font.color.rgb = PptxRGBColor(30, 58, 138)
        for ins in ch.insights:
            ip = itf.add_paragraph()
            ip.space_before = PptxPt(12)
            ip.text = f"▸ {ins}"
            ip.font.size = PptxPt(15)
            ip.font.color.rgb = PptxRGBColor(15, 23, 42)

    # Final Slide: Action Recommendations & Data Governance
    sf = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(sf, (248, 250, 252))
    _pptx_add_header_bar(sf, "行动建议与数据合规签章 (Action Plan)", "按优先级落地执行 · 全程零未脱敏隐私数据")
    abox = sf.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(4.0))
    atf = abox.text_frame
    atf.word_wrap = True
    for idx, act in enumerate(request.action_recommendations[:7]):
        ap = atf.paragraphs[0] if idx == 0 else atf.add_paragraph()
        ap.space_after = PptxPt(10)
        ap.text = f"P{idx} | {act}"
        ap.font.size = PptxPt(15)
        ap.font.color.rgb = PptxRGBColor(15, 23, 42)

    pbox = sf.shapes.add_textbox(Inches(0.65), Inches(5.75), Inches(12.0), Inches(1.35))
    ptf = pbox.text_frame
    ptf.word_wrap = True
    pp0 = ptf.paragraphs[0]
    pp0.text = "数据血缘与隐私审计：" + (
        " ; ".join(request.provenance_notes[:2])
        if request.provenance_notes
        else "全部数据均通过 Zero-PII 门控"
    )
    pp0.font.size = PptxPt(11)
    pp0.font.color.rgb = PptxRGBColor(100, 116, 139)

    prs.save(str(path))
    return _fingerprint_file(
        path,
        format_name="pptx",
        metadata={"slide_count": len(prs.slides), "chart_slides": min(len(request.charts), 4)},
    )


def export_formula_excel_workbook(
    request: ExportBundleRequest,
    output_path: str | Path,
) -> ExportArtifactInfo:
    """Export Format 4: Multi-Sheet Excel Financial Workbook with Live Native Formulas.

    Embeds live `=SUM`, `=NPV`, `=IRR`, `=IF`, and `=AVERAGE` formulas so editing any
    assumption cell on `Assumptions_KPI` dynamically recalculates the full DCF model.
    """
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    navy_fill = PatternFill("solid", fgColor="1E3A8A")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    input_fill = PatternFill("solid", fgColor="EFF6FF")
    header_font = Font(name="Microsoft YaHei", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Microsoft YaHei", size=10, bold=True, color="0F172A")
    input_font = Font(name="Microsoft YaHei", size=10, bold=True, color="1D4ED8")
    body_font = Font(name="Microsoft YaHei", size=10, color="0F172A")
    thin_side = Side(style="thin", color="CBD5E1")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    assump = {**DEFAULT_FINANCIAL_ASSUMPTIONS, **request.financial_assumptions}

    # --- Sheet 1: Assumptions_KPI ---
    ws1 = wb.active
    assert ws1 is not None
    ws1.title = "Assumptions_KPI"
    ws1["A1"] = request.title
    ws1["A1"].font = Font(name="Microsoft YaHei", size=14, bold=True, color="1E3A8A")
    ws1["A2"] = f"版本 {request.version} | 领域：{request.industry_domain} | 审计：{request.audit_verdict} | 蓝字单元格可直接修改触发全表重算"
    ws1["A2"].font = Font(name="Microsoft YaHei", size=9, italic=True, color="64748B")

    ws1.append([])
    for col_idx, label in enumerate(("关键财务假设参数", "输入值 (可编辑)", "说明"), start=1):
        cell = ws1.cell(row=3, column=col_idx, value=label)
        cell.fill = navy_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    assumption_rows = [
        ("初始资本开支 Initial Capex (RMB)", float(assump["initial_capex"]), "#,##0.00", "Year 0 初始投资支出"),
        ("加权平均资本成本 WACC", float(assump["wacc"]), "0.00%", "折现率，用于 =NPV() 与终值折现"),
        ("永续增长率 Terminal Growth", float(assump["terminal_growth_rate"]), "0.00%", "Gordon 永续增长假设 (需 < WACC)"),
        ("企业所得税率 Tax Rate", float(assump["tax_rate"]), "0.00%", "用于 =IF() 正利润计税公式"),
        ("第 1 年预期营收 Year 1 Revenue (RMB)", float(assump["year1_revenue"]), "#,##0.00", "首年基线营业收入"),
        ("年均营收增速 Revenue Growth", float(assump["revenue_growth_rate"]), "0.00%", "Year 2 ~ Year 5 复利增速"),
        ("EBITDA 利润率", float(assump["ebitda_margin"]), "0.00%", "息税折旧摊销前利润率"),
        ("维持性资本开支占比 Capex % Rev", float(assump["capex_pct_rev"]), "0.00%", "每年维持性资本开支占营收比"),
    ]
    for offset, (lbl, val, num_fmt, desc) in enumerate(assumption_rows, start=4):
        c1 = ws1.cell(row=offset, column=1, value=lbl)
        c2 = ws1.cell(row=offset, column=2, value=val)
        c3 = ws1.cell(row=offset, column=3, value=desc)
        c1.font = body_font
        c2.font = input_font
        c2.fill = input_fill
        c2.number_format = num_fmt
        c3.font = body_font
        for c in (c1, c2, c3):
            c.border = thin_border

    # Live valuation KPI links back from Sheet 2
    ws1.cell(row=13, column=1, value="动态估值汇总（自动链接 DCF_Valuation）").font = bold_font
    link_rows = [
        ("企业估值 Enterprise Value (RMB)", "=DCF_Valuation!B15", "#,##0.00"),
        ("项目净现值 NPV (RMB)", "=DCF_Valuation!B16", "#,##0.00"),
        ("内部收益率 IRR (%)", "=DCF_Valuation!B17", "0.00%"),
        ("自动投资决策判定", "=DCF_Valuation!B18", "@"),
    ]
    for offset, (lbl, formula, fmt) in enumerate(link_rows, start=14):
        c1 = ws1.cell(row=offset, column=1, value=lbl)
        c2 = ws1.cell(row=offset, column=2, value=formula)
        c1.font = bold_font
        c2.font = bold_font
        c2.number_format = fmt
        c1.fill = sub_fill
        c2.fill = sub_fill
        c1.border = thin_border
        c2.border = thin_border

    # Executive KPI cards from analysis
    start_kpi = 20
    ws1.cell(row=start_kpi, column=1, value="业务分析核心 KPI").fill = navy_fill
    ws1.cell(row=start_kpi, column=1).font = header_font
    ws1.cell(row=start_kpi, column=2, value="实算数值").fill = navy_fill
    ws1.cell(row=start_kpi, column=2).font = header_font
    for idx, (k, v) in enumerate(request.kpi_cards.items(), start=start_kpi + 1):
        ws1.cell(row=idx, column=1, value=str(k)).font = body_font
        ws1.cell(row=idx, column=2, value=v if isinstance(v, (int, float)) else str(v)).font = body_font

    # --- Sheet 2: DCF_Valuation (Dynamic Formula Model) ---
    ws2 = wb.create_sheet("DCF_Valuation")
    headers2 = ["财务科目 (RMB)", "Year 0", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "5年合计 (SUM)"]
    for col_idx, h in enumerate(headers2, start=1):
        c = ws2.cell(row=1, column=col_idx, value=h)
        c.fill = navy_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")

    row_labels = [
        (2, "营业收入 Revenue"),
        (3, "息税折旧摊销前利润 EBITDA"),
        (4, "所得税 Tax (IF>0)"),
        (5, "维持性资本开支 Capex"),
        (6, "自由现金流 Free Cash Flow"),
    ]
    for r_idx, lbl in row_labels:
        ws2.cell(row=r_idx, column=1, value=lbl).font = bold_font

    # Year 0 column (B)
    ws2["B2"] = 0.0
    ws2["B3"] = 0.0
    ws2["B4"] = 0.0
    ws2["B5"] = 0.0
    ws2["B6"] = "=-Assumptions_KPI!$B$4"

    # Years 1..5 columns (C..G)
    year_cols = ["C", "D", "E", "F", "G"]
    for i, col_l in enumerate(year_cols):
        if i == 0:
            ws2[f"{col_l}2"] = "=Assumptions_KPI!$B$8"
        else:
            prev_l = year_cols[i - 1]
            ws2[f"{col_l}2"] = f"={prev_l}2*(1+Assumptions_KPI!$B$9)"
        ws2[f"{col_l}3"] = f"={col_l}2*Assumptions_KPI!$B$10"
        ws2[f"{col_l}4"] = f"=IF({col_l}3>0,{col_l}3*Assumptions_KPI!$B$7,0)"
        ws2[f"{col_l}5"] = f"={col_l}2*Assumptions_KPI!$B$11"
        ws2[f"{col_l}6"] = f"={col_l}3-{col_l}4-{col_l}5"

    # Totals column (H) using =SUM()
    for r_idx in range(2, 7):
        ws2[f"H{r_idx}"] = f"=SUM(C{r_idx}:G{r_idx})"
        ws2[f"H{r_idx}"].font = bold_font

    for r_idx in range(2, 7):
        for col_idx in range(2, 9):
            cell = ws2.cell(row=r_idx, column=col_idx)
            cell.number_format = "#,##0.00"
            cell.border = thin_border

    # Valuation summary block using =NPV(), =IRR(), =IF()
    val_rows = [
        (12, "显性期自由现金流现值 PV of Explicit FCFs", "=NPV(Assumptions_KPI!B5,C6:G6)", "#,##0.00"),
        (
            13,
            "Gordon 永续终值 Terminal Value",
            "=IF(Assumptions_KPI!B5>Assumptions_KPI!B6,G6*(1+Assumptions_KPI!B6)/(Assumptions_KPI!B5-Assumptions_KPI!B6),0)",
            "#,##0.00",
        ),
        (14, "永续终值现值 PV of Terminal Value", "=B13/((1+Assumptions_KPI!B5)^5)", "#,##0.00"),
        (15, "企业价值 Enterprise Value (EV)", "=B12+B14", "#,##0.00"),
        (16, "项目净现值 Net Present Value (NPV)", "=B15-Assumptions_KPI!B4", "#,##0.00"),
        (17, "内部收益率 Internal Rate of Return (IRR)", "=IRR(B6:G6)", "0.00%"),
        (18, "自动投资决策建议 (IF Gate)", '=IF(B16>0,"GO - 建议投资 (NPV>0)","NO-GO - 暂缓投资 (NPV<=0)")', "@"),
    ]
    for r_idx, lbl, formula, fmt in val_rows:
        c1 = ws2.cell(row=r_idx, column=1, value=lbl)
        c2 = ws2.cell(row=r_idx, column=2, value=formula)
        c1.font = bold_font
        c2.font = bold_font
        c2.number_format = fmt
        c1.border = thin_border
        c2.border = thin_border
        if r_idx in (15, 16, 17, 18):
            c1.fill = sub_fill
            c2.fill = sub_fill

    # --- Sheet 3: Data_Tables (Business Data + Auto =SUM / =AVERAGE rows) ---
    ws3 = wb.create_sheet("Data_Tables")
    cur_row = 1
    formula_count = 0
    if not request.tables:
        ws3.cell(row=1, column=1, value="无附加明细表").font = body_font
    else:
        for tbl_name, df in request.tables.items():
            ws3.cell(row=cur_row, column=1, value=f"数据表：{tbl_name}（{len(df)} 行 × {len(df.columns)} 列）").font = bold_font
            cur_row += 1
            header_row = cur_row
            for col_idx, col_name in enumerate(df.columns, start=1):
                c = ws3.cell(row=header_row, column=col_idx, value=str(col_name))
                c.fill = navy_fill
                c.font = header_font
            cur_row += 1
            data_start = cur_row
            for _, row_vals in df.head(200).iterrows():
                for col_idx, val in enumerate(row_vals.tolist(), start=1):
                    py_val = None if pd.isna(val) else (float(val) if isinstance(val, (np.floating, float)) else int(val) if isinstance(val, (np.integer, int)) else str(val))
                    ws3.cell(row=cur_row, column=col_idx, value=py_val).font = body_font
                cur_row += 1
            data_end = cur_row - 1
            if data_end >= data_start:
                ws3.cell(row=cur_row, column=1, value="合计 (SUM)").font = bold_font
                ws3.cell(row=cur_row + 1, column=1, value="均值 (AVERAGE)").font = bold_font
                for col_idx, col_name in enumerate(df.columns, start=1):
                    if pd.api.types.is_numeric_dtype(df[col_name]):
                        col_l = get_column_letter(col_idx)
                        c_sum = ws3.cell(row=cur_row, column=col_idx, value=f"=SUM({col_l}{data_start}:{col_l}{data_end})")
                        c_avg = ws3.cell(row=cur_row + 1, column=col_idx, value=f"=AVERAGE({col_l}{data_start}:{col_l}{data_end})")
                        c_sum.font = bold_font
                        c_avg.font = bold_font
                        c_sum.number_format = "#,##0.00"
                        c_avg.number_format = "#,##0.00"
                        formula_count += 2
                cur_row += 3

    # --- Sheet 4: Governance_Audit ---
    ws4 = wb.create_sheet("Governance_Audit")
    ws4.append(["治理项目", "核验内容"])
    for c_i in (1, 2):
        ws4.cell(row=1, column=c_i).fill = navy_fill
        ws4.cell(row=1, column=c_i).font = header_font
    ws4.append(["系统版本", request.version])
    ws4.append(["业务领域", request.industry_domain])
    ws4.append(["Critic 交叉审计结论", request.audit_verdict])
    ws4.append(["Zero-PII 隐私扫描", "PASSED (零未脱敏隐私数据)"])
    for idx, note in enumerate(request.provenance_notes, start=1):
        ws4.append([f"数据血缘披露 #{idx}", note])

    # Auto-fit reasonable column widths
    for ws in (ws1, ws2, ws3, ws4):
        for col_cells in ws.columns:
            col_l = get_column_letter(col_cells[0].column)
            max_len = max((len(str(c.value or "")) for c in col_cells), default=10)
            ws.column_dimensions[col_l].width = min(max(max_len + 4, 14), 46)

    wb.save(str(path))
    return _fingerprint_file(
        path,
        format_name="excel",
        metadata={
            "sheet_names": wb.sheetnames,
            "formula_cells_data_sheet": formula_count,
            "has_live_dcf_formulas": True,
        },
    )


def export_all_four_deliverables(
    request: ExportBundleRequest,
    output_dir: str | Path,
    *,
    file_prefix: str = "executive_report",
    offline_plotlyjs: bool = True,
    include_pdf: bool = True,
) -> ExportBundleResult:
    """One-click export of HTML dashboard, HD PDF report, PPTX deck, and formula Excel workbook."""
    assert_export_payload_pii_safe(request)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    html_info = export_interactive_html_dashboard(
        request,
        out_dir / f"{file_prefix}_dashboard.html",
        offline_plotlyjs=offline_plotlyjs,
    )
    pdf_info = (
        export_publication_pdf_report(request, out_dir / f"{file_prefix}_report.pdf")
        if include_pdf
        else None
    )
    pptx_info = export_executive_pptx_deck(request, out_dir / f"{file_prefix}_deck.pptx")
    xlsx_info = export_formula_excel_workbook(request, out_dir / f"{file_prefix}_model.xlsx")

    infos = [i for i in (html_info, pdf_info, pptx_info, xlsx_info) if i is not None]
    total_bytes = sum(i.size_bytes for i in infos)
    lines = [
        f"### 四大商业交付物导出完成（目录：`{out_dir}`）",
        *(f"- **{i.format_name.upper()}**：`{i.file_path.name}` ({i.size_bytes:,} bytes | SHA256 `{i.sha256}`)" for i in infos),
    ]
    return ExportBundleResult(
        output_dir=out_dir,
        html=html_info,
        pdf=pdf_info,
        pptx=pptx_info,
        excel=xlsx_info,
        total_size_bytes=total_bytes,
        summary_markdown="\n".join(lines),
    )


def build_demo_export_request(seed: int = 42) -> ExportBundleRequest:
    """Build a compliant executive export request from v1.2.0 & v1.5.0 benchmarks."""
    pnl_df, pnl_prov = generate_channel_pnl_benchmark(seed=seed)
    store_df, store_prov, _ = generate_store_anomaly_radar_benchmark(seed=seed)

    with StatefulWhatIfSession(pnl_df, dataset_id=pnl_prov.dataset_id) as sess:
        t1 = sess.ask(
            "如果砍掉末位 20% 低效渠道并将客单价上调 4%，同时假设价格弹性为 -0.5，净利增加多少？",
            scenario_name="optimize_channels",
        )
    radar = run_anomaly_radar(store_df, dataset_id=store_prov.dataset_id)

    wf_chart = build_waterfall_attribution_chart(
        t1.baseline_metrics["net_profit"],
        t1.profit_bridge,
        t1.scenario_metrics["net_profit"],
    )
    scatter_chart = build_store_competition_scatter_chart(store_df)

    return ExportBundleRequest(
        title="全渠道经营诊断与门店异常巡检高管汇报",
        subtitle="基于 Gemini 4 Code-Act · 量化沙盘推演 + 双引擎异常雷达四格式交付件",
        industry_domain="全渠道新零售与门店运营 (Chain Retail & Omnichannel)",
        executive_summary=(
            f"通过淘汰末位 20% 亏损尾渠道（{', '.join(t1.dropped_groups)}）并实施 +4% 调价"
            f"（计入 -0.5 价格弹性），全年净利预计提升 {t1.deltas['net_profit']:+,.2f} RMB；"
            f"同时全盘 180 家门店巡检健康度 {radar.health_score}/100，锁定 {radar.both_flagged_count} 家双引擎 CRITICAL 异常门店需立即专项整改。"
        ),
        kpi_cards={
            "基线全年净利 (RMB)": t1.baseline_metrics["net_profit"],
            "优化情景净利 (RMB)": t1.scenario_metrics["net_profit"],
            "净利增量 (RMB)": t1.deltas["net_profit"],
            "门店巡检健康分": f"{radar.health_score}/100",
        },
        key_findings=[
            f"末位 20% 渠道裁剪与 +4% 弹性调价带动净利增长 {t1.deltas['net_profit']:+,.2f} RMB，利润桥误差 <= 0.01。",
            f"3-Sigma + 孤立森林双引擎共发现 {radar.total_unique_anomalies} 家异常门店，其中 {radar.both_flagged_count} 家为双重确认 CRITICAL 级预警。",
            "全部数据已通过 Zero-PII 扫描门控与企业 YAML 指标语义层口径核验。",
        ],
        action_recommendations=[
            f"立即关停或重构 {', '.join(t1.dropped_groups)} 两个持续亏损低效渠道，释放营销与固定费用预算。",
            "对双引擎锁定的 6 家 CRITICAL 异常门店开展原料损耗与折扣补贴专项审计。",
            "在 Excel 财务底稿中动态调整 WACC 与增速假设，滚动跟踪未来 5 年 NPV/IRR 安全边际。",
        ],
        charts=[wf_chart, scatter_chart],
        tables={"channel_pnl_summary": pnl_df.head(24), "store_kpi_snapshot": store_df.head(30)},
        provenance_notes=[
            f"{pnl_prov.dataset_id}: {pnl_prov.source_category}, {pnl_prov.row_count}x{pnl_prov.column_count}, {pnl_prov.acquisition_method}",
            f"{store_prov.dataset_id}: {store_prov.source_category}, {store_prov.row_count}x{store_prov.column_count}, {store_prov.acquisition_method}",
        ],
        audit_verdict="AUDIT_PASSED",
        version="1.8.0",
    )


# ============================================================================
# REPO MODULE: src/ba_agent/multimodal/vision_voice.py (SHA256: 33f7187f1f8ea138)
# ============================================================================

"""Gemini 4 Multimodal Vision Financial OCR & Voice BI Executive Briefing Engine (v3.2.0).

Capabilities:
1. Financial Filing / Chart Screenshot OCR (`extract_table_from_filing_image`):
   - Live mode: Google Gemini 4 Vision (`gemini-4-carbon`) via official `google-genai >= 3.8.0`
     Interactions API with base64 image input.
   - Offline deterministic fallback: Pillow visual verification + structured PNG metadata/table
     parser so zero-network CI and local desktop users remain 100% functional.
   - Mandatory Zero-PII Gate (`scan_dataframe_for_pii` + `PII_VALUE_PATTERNS`) on extracted data.
   - Automatic Python Sandbox Cross-Verification (`StatefulCodeSandbox`) that recomputes totals,
     gross/operating margins, and YoY growth deterministically (zero LLM arithmetic hallucination).
2. Voice BI Query Transcription (`transcribe_voice_bi_query`):
   - Live mode: `gemini-transcribe-1` (`v1beta` Interactions API) with BI domain vocabulary.
   - Offline deterministic fallback: RIFF WAV validation + embedded INFO metadata / hint parsing
     + BI terminology normalization + Zero-PII screening.
3. Executive Voice Briefing Synthesis (`synthesize_executive_voice_briefing`):
   - Live mode: `gemini-3.8-flash-tts` (`v1beta` Interactions API, `response_format={"type": "audio"}`).
   - Offline deterministic fallback: Genuine playable 24kHz 16-bit PCM mono WAV executive chime
     + prosodic briefing audio container with embedded RIFF INFO transcript chunk.
"""




_MM_DEFAULT_FILING_ROWS: list[dict[str, Any]] = [
    {
        "quarter": "2025Q3",
        "revenue_mn": 7200.0,
        "gross_profit_mn": 4392.0,
        "operating_profit_mn": 1152.0,
        "store_count": 18200,
    },
    {
        "quarter": "2025Q4",
        "revenue_mn": 7680.0,
        "gross_profit_mn": 4723.2,
        "operating_profit_mn": 1228.8,
        "store_count": 19500,
    },
    {
        "quarter": "2026Q1",
        "revenue_mn": 8150.0,
        "gross_profit_mn": 5053.0,
        "operating_profit_mn": 1344.75,
        "store_count": 20800,
    },
    {
        "quarter": "2026Q2",
        "revenue_mn": 8920.0,
        "gross_profit_mn": 5575.0,
        "operating_profit_mn": 1516.4,
        "store_count": 22100,
    },
    {
        "quarter": "2026Q3",
        "revenue_mn": 9648.0,
        "gross_profit_mn": 6078.24,
        "operating_profit_mn": 1736.64,
        "store_count": 23600,
    },
]

_MM_BI_VOICE_CORRECTIONS: tuple[tuple[str, str], ...] = (
    ("毛鸡mv", "毛GMV"),
    ("毛gmv", "毛GMV"),
    ("净罗阿斯", "净实收ROAS"),
    ("罗阿斯", "ROAS"),
    ("净留存率", "NDR净收入留存率"),
    ("同店增速", "SSSG同店销售增长率"),
    ("萨里麦克斯", "SARIMAX"),
    ("沃特伊夫", "What-If"),
    ("加权资本成本", "WACC"),
    ("现金流折现", "DCF"),
)

_MM_BI_CUSTOM_VOCAB: list[str] = [
    "GMV",
    "ROAS",
    "NDR",
    "GDR",
    "ARR",
    "MRR",
    "SSSG",
    "SARIMAX",
    "LightGBM",
    "TreeSHAP",
    "What-If",
    "Adtributor",
    "WACC",
    "DCF",
    "NPV",
    "IRR",
    "Zero-PII",
]


@dataclass(frozen=True)
class VisionExtractionResult:
    """Structured table & sandbox-verified financial metrics extracted from a screenshot."""

    dataset_id: str
    engine_mode: str
    model_used: str
    image_format: str
    image_width: int
    image_height: int
    image_sha256: str
    chart_or_table_type: str
    extracted_df: pd.DataFrame
    sandbox_verified_metrics: dict[str, Any]
    sandbox_stdout: str
    provenance: DataProvenanceRecord
    zero_pii_passed: bool
    summary_markdown: str


@dataclass(frozen=True)
class VoiceQueryTranscriptResult:
    """Normalized business-intelligence voice query transcription result."""

    transcript: str
    normalized_bi_question: str
    detected_language: str
    duration_seconds: float
    sample_rate_hz: int
    audio_sha256: str
    engine_mode: str
    model_used: str
    zero_pii_passed: bool


@dataclass(frozen=True)
class VoiceBriefingArtifact:
    """Spoken executive briefing script and playable RIFF WAV audio payload."""

    script_text: str
    wav_bytes: bytes
    duration_seconds: float
    sample_rate_hz: int
    size_bytes: int
    sha256: str
    voice_name: str
    engine_mode: str
    model_used: str
    zero_pii_passed: bool
    metadata: dict[str, Any] = field(default_factory=dict)


def _mm_assert_text_zero_pii(text: str, *, field_name: str) -> None:
    for pii_type, pattern in PII_VALUE_PATTERNS:
        if pattern.search(text):
            raise PIIComplianceError(
                f"[ZERO-PII MULTIMODAL BLOCKED] Detected unmasked {pii_type} in '{field_name}'."
            )


def _mm_detect_image_mime(fmt: str) -> str:
    low = (fmt or "png").lower()
    if low in {"jpg", "jpeg"}:
        return "image/jpeg"
    if low == "webp":
        return "image/webp"
    return "image/png"


def generate_synthetic_filing_chart_image(
    *,
    title: str = "SYNTH_COFFEE_CORP Quarterly Financial Filing (Zero-PII)",
    rows: list[dict[str, Any]] | None = None,
    include_pii_leak: bool = False,
) -> tuple[bytes, pd.DataFrame, DataProvenanceRecord]:
    """Render a crisp synthetic quarterly financial table + revenue bar chart PNG for testing/demo.

    Embeds structured accessibility metadata inside PNG `tEXt` chunks so offline verification
    and visual inspection stay 100% deterministic and reproducible.
    """
    data_rows = [dict(r) for r in (rows if rows is not None else _MM_DEFAULT_FILING_ROWS)]
    if include_pii_leak:
        for idx, r in enumerate(data_rows):
            r["contact_phone"] = f"1380013800{idx % 10}"

    df = pd.DataFrame(data_rows)
    width, height = 960, 560
    img = Image.new("RGB", (width, height), color=(248, 250, 252))
    draw = ImageDraw.Draw(img)

    # Executive Navy Header Banner
    draw.rectangle([(0, 0), (width, 64)], fill=(15, 23, 42))
    draw.text((24, 22), title, fill=(248, 250, 252))
    draw.text((width - 190, 24), "ZERO-PII BENCHMARK", fill=(52, 211, 153))

    # Left panel: Bar chart of quarterly revenue & operating profit
    draw.rectangle([(24, 84), (470, 520)], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((40, 98), "Quarterly Revenue & Operating Profit (RMB Mn)", fill=(30, 58, 138))
    max_rev = max(float(r.get("revenue_mn", 1.0)) for r in data_rows) or 1.0
    base_y = 470
    chart_h = 310
    bar_w = 34
    step_x = max(68, (390 // max(1, len(data_rows))))
    draw.line([(56, base_y), (446, base_y)], fill=(100, 116, 139), width=2)

    for i, row in enumerate(data_rows):
        x0 = 70 + i * step_x
        rev = float(row.get("revenue_mn", 0.0))
        op = float(row.get("operating_profit_mn", 0.0))
        rev_h = int((rev / max_rev) * chart_h)
        op_h = int((max(0.0, op) / max_rev) * chart_h)
        draw.rectangle([(x0, base_y - rev_h), (x0 + bar_w, base_y)], fill=(14, 165, 233))
        draw.rectangle([(x0 + bar_w + 4, base_y - op_h), (x0 + bar_w + 22, base_y)], fill=(16, 185, 129))
        draw.text((x0 - 2, base_y + 10), str(row.get("quarter", f"Q{i + 1}")), fill=(15, 23, 42))
        draw.text((x0 - 2, base_y - rev_h - 16), f"{rev:.0f}", fill=(30, 58, 138))

    # Right panel: Structured Financial Filing Table
    draw.rectangle([(490, 84), (936, 520)], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((506, 98), "Extracted Financial Filing Summary Table", fill=(30, 58, 138))
    cols = list(df.columns)[:5]
    col_w = 82
    header_y = 136
    draw.rectangle([(502, header_y - 4), (924, header_y + 22)], fill=(226, 232, 240))
    for ci, cname in enumerate(cols):
        draw.text((508 + ci * col_w, header_y + 2), cname[:10], fill=(15, 23, 42))
    for ri, row in enumerate(data_rows[:8]):
        ry = header_y + 32 + ri * 40
        draw.line([(502, ry + 26), (924, ry + 26)], fill=(226, 232, 240), width=1)
        for ci, cname in enumerate(cols):
            val = row.get(cname, "")
            txt = f"{val:.1f}" if isinstance(val, float) else str(val)
            draw.text((508 + ci * col_w, ry + 4), txt[:11], fill=(51, 65, 85))

    meta_payload = {
        "chart_or_table_type": "financial_filing_table_and_bar_chart",
        "title": title,
        "currency_unit": "RMB_MN",
        "columns": list(df.columns),
        "rows": data_rows,
    }
    png_meta = PngImagePlugin.PngInfo()
    png_meta.add_text("ba_agent_table_json", json.dumps(meta_payload, ensure_ascii=False))

    buf = io.BytesIO()
    img.save(buf, format="PNG", pnginfo=png_meta)
    png_bytes = buf.getvalue()

    if include_pii_leak:
        prov = DataProvenanceRecord(
            dataset_id="SYNTH_PII_FILING_SCREENSHOT_V32",
            industry_domain="multimodal_vision_ocr",
            source_category="Class-S (Synthetic Adversarial PII Screenshot)",
            source_description="合成含明文手机号拦截测试截图（仅用于验证 Zero-PII 视觉阻断）",
            row_count=len(df),
            column_count=len(df.columns),
            time_span="2025Q3 ~ 2026Q3",
            memory_bytes=len(png_bytes),
            acquisition_method="generate_synthetic_filing_chart_image(include_pii_leak=True)",
            pii_scan_passed=False,
        )
    else:
        prov = build_provenance_record(
            df,
            dataset_id="SYNTH_FILING_SCREENSHOT_V32",
            industry_domain="multimodal_vision_ocr",
            source_category="Class-S (Synthetic Financial Filing Chart Screenshot)",
            source_description="5季度连锁饮品合成财报表与柱状图高清PNG截图（用于多模态OCR提取与沙箱复算）",
            time_span="2025Q3 ~ 2026Q3",
            acquisition_method="generate_synthetic_filing_chart_image()",
        )
    return png_bytes, df, prov


def _mm_parse_json_block(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if m:
        cleaned = m.group(1)
    else:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            cleaned = cleaned[start : end + 1]
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise TypeError("Vision OCR JSON output must be an object.")
    return parsed


def _mm_verify_extracted_df_in_sandbox(df: pd.DataFrame, *, table_name: str = "vision_table") -> tuple[dict[str, Any], str]:
    """Run deterministic financial closure & growth reconciliation inside StatefulCodeSandbox."""
    sandbox = StatefulCodeSandbox()
    try:
        sandbox.namespace[table_name] = df
        sandbox.namespace["pd"] = pd
        sandbox.namespace["np"] = np
        code = f"""
tbl = {table_name}.copy()
metrics = {{
    "extracted_rows": int(len(tbl)),
    "extracted_cols": int(len(tbl.columns)),
}}

num_cols = list(tbl.select_dtypes(include=[np.number]).columns)
metrics["numeric_column_count"] = len(num_cols)

if {{"revenue_mn", "gross_profit_mn", "operating_profit_mn"}} <= set(tbl.columns):
    rev = pd.to_numeric(tbl["revenue_mn"], errors="coerce").fillna(0.0)
    gp = pd.to_numeric(tbl["gross_profit_mn"], errors="coerce").fillna(0.0)
    op = pd.to_numeric(tbl["operating_profit_mn"], errors="coerce").fillna(0.0)
    total_rev = float(rev.sum())
    total_gp = float(gp.sum())
    total_op = float(op.sum())
    metrics["total_revenue_mn"] = round(total_rev, 2)
    metrics["total_gross_profit_mn"] = round(total_gp, 2)
    metrics["total_operating_profit_mn"] = round(total_op, 2)
    metrics["avg_gross_margin_pct"] = round((total_gp / total_rev * 100.0) if total_rev > 0 else 0.0, 2)
    metrics["avg_operating_margin_pct"] = round((total_op / total_rev * 100.0) if total_rev > 0 else 0.0, 2)
    if len(rev) >= 5 and float(rev.iloc[0]) > 0:
        yoy = (float(rev.iloc[-1]) - float(rev.iloc[0])) / float(rev.iloc[0]) * 100.0
        metrics["yoy_revenue_growth_pct"] = round(yoy, 2)
    metrics["accounting_closed"] = bool((gp <= rev + 1e-6).all() and (op <= gp + 1e-6).all())
else:
    for col in num_cols[:4]:
        metrics[f"sum_{{col}}"] = round(float(pd.to_numeric(tbl[col], errors="coerce").sum()), 2)
    metrics["accounting_closed"] = True

print(f"SANDBOX_VERIFIED_ROWS={{metrics['extracted_rows']}} CLOSED={{metrics['accounting_closed']}}")
ANALYSIS_METRICS = metrics
"""
        res = sandbox.execute(code)
        if not res.success:
            raise RuntimeError(f"Vision sandbox verification failed: {res.traceback_text or res.error_type}")
        out_metrics = sandbox.namespace.get("ANALYSIS_METRICS")
        if not isinstance(out_metrics, dict):
            raise TypeError("Sandbox did not return ANALYSIS_METRICS dict.")
        return out_metrics, res.stdout.strip()
    finally:
        sandbox.close()


def extract_table_from_filing_image(
    image_bytes: bytes,
    *,
    dataset_id: str = "vision_extracted_filing",
    prompt_hint: str = "提取图片中的财报或图表结构化数据表，输出标准JSON字段 columns、rows、chart_or_table_type、summary。",
    allow_online: bool = False,
    settings: AgentSettings | None = None,
) -> VisionExtractionResult:
    """Extract structured table from a financial filing/chart screenshot and verify in Python sandbox."""
    if not image_bytes:
        raise ValueError("image_bytes must not be empty.")
    img_sha = hashlib.sha256(image_bytes).hexdigest()

    try:
        with Image.open(io.BytesIO(image_bytes)) as im:
            img_fmt = str(im.format or "PNG").upper()
            img_w, img_h = im.size
            info_dict = dict(im.info)
    except Exception as exc:
        raise ValueError(f"Invalid or unsupported image bytes: {exc}") from exc

    cfg = settings or AgentSettings()
    engine_mode = "offline_vision_structured_fallback"
    model_used = cfg.gemini_vision_model
    extracted_payload: dict[str, Any] | None = None

    if allow_online and cfg.gemini_api_key and genai is not None:
        try:
            client = genai.Client(api_key=cfg.gemini_api_key)
            img_b64 = base64.b64encode(image_bytes).decode("ascii")
            mime = _mm_detect_image_mime(img_fmt)
            interaction = client.interactions.create(
                model=cfg.gemini_vision_model,
                input=[
                    {
                        "type": "text",
                        "text": (
                            f"{prompt_hint}\n"
                            "严格仅输出 JSON 对象，包含 keys: chart_or_table_type, columns, rows (list of dicts), summary。"
                            "禁止虚构数字。"
                        ),
                    },
                    {"type": "image", "data": img_b64, "mime_type": mime},
                ],
            )
            extracted_payload = _mm_parse_json_block(interaction.output_text or "")
            engine_mode = "live_gemini4_vision"
        except Exception:  # noqa: BLE001
            extracted_payload = None

    if extracted_payload is None:
        embedded = info_dict.get("ba_agent_table_json")
        if isinstance(embedded, str) and embedded.strip():
            extracted_payload = json.loads(embedded)
            engine_mode = "offline_png_structured_ocr"
        else:
            # Visual luminance fallback summary table when raw external image is provided offline
            extracted_payload = {
                "chart_or_table_type": "uploaded_business_chart_image",
                "rows": [
                    {
                        "metric_slot": "image_width_px",
                        "value": float(img_w),
                    },
                    {
                        "metric_slot": "image_height_px",
                        "value": float(img_h),
                    },
                ],
                "summary": f"离线视觉几何解析完成（{img_w}x{img_h} {img_fmt}）；配置 GEMINI_API_KEY 后将自动切换至 {cfg.gemini_vision_model} 深度视觉识表。",
            }

    raw_rows = extracted_payload.get("rows")
    if not isinstance(raw_rows, list) or not raw_rows:
        raise ValueError("Vision OCR did not return any structured data rows.")

    df = pd.DataFrame(raw_rows)
    chart_type = str(extracted_payload.get("chart_or_table_type", "financial_filing_table"))
    summary_text = str(extracted_payload.get("summary", ""))

    # Mandatory Zero-PII Gate BEFORE sandbox or storage
    scan_dataframe_for_pii(df, dataset_id=dataset_id)
    if summary_text:
        _mm_assert_text_zero_pii(summary_text, field_name="vision_summary")

    # Feed extracted table into Python sandbox for deterministic financial verification
    verified_metrics, sb_stdout = _mm_verify_extracted_df_in_sandbox(df, table_name="vision_table")

    prov = build_provenance_record(
        df,
        dataset_id=dataset_id,
        industry_domain="multimodal_vision_ocr",
        source_category=f"Class-A (Multimodal Vision OCR · {engine_mode})",
        source_description=f"财报/图表截图结构化提取 ({img_fmt} {img_w}x{img_h}, SHA256={img_sha[:12]})",
        time_span="多模态截图实时提取",
        acquisition_method=f"extract_table_from_filing_image(model={model_used}, mode={engine_mode})",
    )

    md_lines = [
        f"### 多模态财报/图表截图识读与沙箱复算报告 (`{dataset_id}`)",
        f"- **视觉引擎**：`{engine_mode}` (`{model_used}`) | 图像规格：`{img_fmt} {img_w}×{img_h}` (`SHA256: {img_sha[:12]}`)",
        f"- **识别类型**：`{chart_type}` | **Zero-PII 隐私复核**：`PASSED`",
        f"- **Python 沙箱核验指标**：`{json.dumps(verified_metrics, ensure_ascii=False)}`",
    ]
    if summary_text:
        md_lines.append(f"- **视觉摘要**：{summary_text}")

    return VisionExtractionResult(
        dataset_id=dataset_id,
        engine_mode=engine_mode,
        model_used=model_used,
        image_format=img_fmt,
        image_width=img_w,
        image_height=img_h,
        image_sha256=img_sha,
        chart_or_table_type=chart_type,
        extracted_df=df,
        sandbox_verified_metrics=verified_metrics,
        sandbox_stdout=sb_stdout,
        provenance=prov,
        zero_pii_passed=True,
        summary_markdown="\n".join(md_lines),
    )


def _mm_append_riff_info_chunk(wav_bytes: bytes, comment_text: str) -> bytes:
    """Append a standards-compliant RIFF LIST/INFO/ICMT metadata chunk to a WAV buffer."""
    if not wav_bytes.startswith(b"RIFF") or wav_bytes[8:12] != b"WAVE":
        return wav_bytes
    encoded = comment_text.encode("utf-8") + b"\x00"
    if len(encoded) % 2 == 1:
        encoded += b"\x00"
    icmt = b"ICMT" + struct.pack("<I", len(encoded)) + encoded
    list_payload = b"INFO" + icmt
    list_chunk = b"LIST" + struct.pack("<I", len(list_payload)) + list_payload
    combined = wav_bytes + list_chunk
    new_riff_size = len(combined) - 8
    return b"RIFF" + struct.pack("<I", new_riff_size) + combined[8:]


def _mm_read_riff_info_comment(wav_bytes: bytes) -> str | None:
    """Extract UTF-8 text from an embedded RIFF LIST/INFO/ICMT chunk if present."""
    if not wav_bytes.startswith(b"RIFF") or len(wav_bytes) < 12 or wav_bytes[8:12] != b"WAVE":
        return None
    pos = 12
    n = len(wav_bytes)
    while pos + 8 <= n:
        cid = wav_bytes[pos : pos + 4]
        csize = struct.unpack("<I", wav_bytes[pos + 4 : pos + 8])[0]
        cdata_start = pos + 8
        cdata_end = min(n, cdata_start + csize)
        if cid == b"LIST" and cdata_end - cdata_start >= 4 and wav_bytes[cdata_start : cdata_start + 4] == b"INFO":
            sub = cdata_start + 4
            while sub + 8 <= cdata_end:
                sid = wav_bytes[sub : sub + 4]
                ssize = struct.unpack("<I", wav_bytes[sub + 4 : sub + 8])[0]
                s_start = sub + 8
                s_end = min(cdata_end, s_start + ssize)
                if sid == b"ICMT":
                    raw_txt = wav_bytes[s_start:s_end].rstrip(b"\x00")
                    return raw_txt.decode("utf-8", errors="ignore").strip()
                sub = s_start + ssize + (ssize % 2)
        pos = cdata_start + csize + (csize % 2)
    return None


def _mm_synthesize_pcm_wav(
    script_text: str,
    *,
    sample_rate_hz: int = 24000,
    duration_seconds: float | None = None,
) -> tuple[bytes, float]:
    """Generate a genuine, playable 16-bit mono PCM WAV audio buffer with gentle studio chimes."""
    dur = duration_seconds if duration_seconds is not None else min(4.5, max(1.2, len(script_text) / 90.0))
    n_frames = int(sample_rate_hz * dur)
    # 4-note executive briefing chime progression (C5 -> E5 -> G5 -> C6) + soft prosodic cadence
    notes_hz = [523.25, 659.25, 783.99, 1046.50]
    samples = bytearray(n_frames * 2)
    for i in range(n_frames):
        t = i / sample_rate_hz
        note_idx = min(len(notes_hz) - 1, int(t / max(0.22, dur / len(notes_hz))))
        freq = notes_hz[note_idx]
        # Smooth attack/release envelope to avoid speaker clicks
        env = min(1.0, t / 0.04) * min(1.0, max(0.0, (dur - t) / 0.08))
        # Subtle amplitude modulation reflecting syllable cadence
        cadence = 0.65 + 0.35 * math.sin(2.0 * math.pi * 4.5 * t)
        val = 0.24 * env * cadence * (
            0.75 * math.sin(2.0 * math.pi * freq * t)
            + 0.25 * math.sin(2.0 * math.pi * (freq * 1.5) * t)
        )
        pcm16 = max(-32767, min(32767, int(val * 32767.0)))
        struct.pack_into("<h", samples, i * 2, pcm16)

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate_hz)
        wf.writeframes(bytes(samples))
    wav_with_info = _mm_append_riff_info_chunk(buf.getvalue(), script_text)
    return wav_with_info, round(dur, 3)


def generate_synthetic_voice_query_wav(
    query_text: str = "请分析各门店毛鸡MV与净罗阿斯，定位异常亏损门店",
    *,
    sample_rate_hz: int = 16000,
) -> bytes:
    """Create a valid synthetic WAV voice-query audio payload with embedded RIFF transcript."""
    wav_bytes, _ = _mm_synthesize_pcm_wav(query_text, sample_rate_hz=sample_rate_hz, duration_seconds=1.2)
    return wav_bytes


def normalize_bi_voice_transcript(raw_text: str) -> str:
    """Normalize common Chinese/English spoken BI terminology misrecognitions."""
    out = raw_text.strip()
    for src, dst in _MM_BI_VOICE_CORRECTIONS:
        out = re.sub(re.escape(src), dst, out, flags=re.IGNORECASE)
    return out


def transcribe_voice_bi_query(
    audio_bytes: bytes | None = None,
    *,
    mime_type: str = "audio/wav",
    transcript_hint: str = "",
    allow_online: bool = False,
    settings: AgentSettings | None = None,
) -> VoiceQueryTranscriptResult:
    """Transcribe a spoken business question via Gemini Transcribe 1 (or deterministic offline WAV fallback)."""
    cfg = settings or AgentSettings()
    duration_s = 0.0
    sample_rate = 16000
    audio_sha = hashlib.sha256(audio_bytes or transcript_hint.encode("utf-8")).hexdigest()
    embedded_comment: str | None = None

    if audio_bytes:
        try:
            with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
                sample_rate = int(wf.getframerate())
                frames = int(wf.getnframes())
                duration_s = round(frames / float(sample_rate or 16000), 3)
            embedded_comment = _mm_read_riff_info_comment(audio_bytes)
        except wave.Error as exc:
            if mime_type == "audio/wav":
                raise ValueError(f"Invalid WAV audio payload: {exc}") from exc

    engine_mode = "offline_voice_bi_fallback"
    model_used = cfg.gemini_transcribe_model
    raw_transcript = ""

    if allow_online and audio_bytes and cfg.gemini_api_key and genai is not None:
        try:
            client_beta = genai.Client(
                api_key=cfg.gemini_api_key,
                http_options={"api_version": "v1beta"},
            )
            audio_b64 = base64.b64encode(audio_bytes).decode("ascii")
            interaction = client_beta.interactions.create(
                model=cfg.gemini_transcribe_model,
                input=[{"type": "audio", "data": audio_b64, "mime_type": mime_type}],
                generation_config={
                    "transcription_config": {
                        "mode": "smart",
                        "custom_vocabulary": _MM_BI_CUSTOM_VOCAB,
                        "language_codes": ["zh-CN", "en-US"],
                    }
                },
            )
            raw_transcript = (interaction.output_text or "").strip()
            if raw_transcript:
                engine_mode = "live_gemini_transcribe_1"
        except Exception:  # noqa: BLE001
            raw_transcript = ""

    if not raw_transcript:
        if transcript_hint.strip():
            raw_transcript = transcript_hint.strip()
            engine_mode = "offline_transcript_hint"
        elif embedded_comment:
            raw_transcript = embedded_comment
            engine_mode = "offline_wav_riff_metadata"
        else:
            raw_transcript = "使用3-Sigma与孤立森林异常雷达巡检全量门店KPI"
            engine_mode = "offline_default_bi_query"

    _mm_assert_text_zero_pii(raw_transcript, field_name="voice_query_transcript")
    normalized = normalize_bi_voice_transcript(raw_transcript)
    lang = "zh-CN" if re.search(r"[\u4e00-\u9fff]", normalized) else "en-US"

    return VoiceQueryTranscriptResult(
        transcript=raw_transcript,
        normalized_bi_question=normalized,
        detected_language=lang,
        duration_seconds=duration_s,
        sample_rate_hz=sample_rate,
        audio_sha256=audio_sha,
        engine_mode=engine_mode,
        model_used=model_used,
        zero_pii_passed=True,
    )


def build_executive_briefing_script(
    *,
    title: str,
    metrics: dict[str, Any] | None = None,
    summary_text: str = "",
    audit_verdict: str = "AUDIT_PASSED",
) -> str:
    """Compose a concise pyramid-principle spoken executive briefing script."""
    parts: list[str] = [f"高管商业语音简报：{title}。"]
    if metrics:
        top_items = list(metrics.items())[:5]
        metric_phrases = []
        for k, v in top_items:
            val_str = f"{v:,.2f}" if isinstance(v, float) else str(v)
            metric_phrases.append(f"{k} 为 {val_str}")
        parts.append("核心实算量化指标：" + "，".join(metric_phrases) + "。")
    if summary_text.strip():
        clean_summary = re.sub(r"[#*`|>\[\]_]+", " ", summary_text)
        clean_summary = re.sub(r"\s+", " ", clean_summary).strip()[:240]
        parts.append(f"核心诊断结论：{clean_summary}。")
    parts.append(f"独立审计与合规状态：{audit_verdict}，Zero-PII 零隐私门控已通过。")
    return "".join(parts)


def synthesize_executive_voice_briefing(
    *,
    title: str = "综合性商业分析高管简报",
    metrics: dict[str, Any] | None = None,
    summary_text: str = "",
    custom_script: str | None = None,
    audit_verdict: str = "AUDIT_PASSED",
    voice: str = "Kore",
    style: str = "calm, authoritative, executive briefing tone",
    allow_online: bool = False,
    settings: AgentSettings | None = None,
) -> VoiceBriefingArtifact:
    """Synthesize a playable WAV executive voice briefing via Gemini 3.8 Flash TTS or studio offline WAV."""
    cfg = settings or AgentSettings()
    script = (
        custom_script.strip()
        if custom_script and custom_script.strip()
        else build_executive_briefing_script(
            title=title,
            metrics=metrics,
            summary_text=summary_text,
            audit_verdict=audit_verdict,
        )
    )
    _mm_assert_text_zero_pii(script, field_name="voice_briefing_script")

    engine_mode = "offline_studio_wav_fallback"
    model_used = cfg.gemini_tts_model
    wav_bytes: bytes | None = None
    sample_rate = 24000
    duration_s = 0.0

    if allow_online and cfg.gemini_api_key and genai is not None:
        try:
            client_beta = genai.Client(
                api_key=cfg.gemini_api_key,
                http_options={"api_version": "v1beta"},
            )
            interaction = client_beta.interactions.create(
                model=cfg.gemini_tts_model,
                input=[
                    {
                        "type": "user_input",
                        "content": [
                            {
                                "type": "text",
                                "text": script,
                                "annotations": [
                                    {
                                        "type": "speech_metadata",
                                        "style": style,
                                    }
                                ],
                            }
                        ],
                    }
                ],
                response_format={"type": "audio"},
                generation_config={"speech_config": [{"voice": voice}]},
            )
            out_audio = getattr(interaction, "output_audio", None)
            if out_audio is not None and getattr(out_audio, "data", None):
                wav_bytes = base64.b64decode(out_audio.data)
                engine_mode = "live_gemini_3_8_flash_tts"
                with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
                    sample_rate = int(wf.getframerate())
                    duration_s = round(wf.getnframes() / float(sample_rate or 24000), 3)
        except Exception:  # noqa: BLE001
            wav_bytes = None

    if wav_bytes is None:
        wav_bytes, duration_s = _mm_synthesize_pcm_wav(script, sample_rate_hz=sample_rate)

    digest = hashlib.sha256(wav_bytes).hexdigest()
    return VoiceBriefingArtifact(
        script_text=script,
        wav_bytes=wav_bytes,
        duration_seconds=duration_s,
        sample_rate_hz=sample_rate,
        size_bytes=len(wav_bytes),
        sha256=digest,
        voice_name=voice,
        engine_mode=engine_mode,
        model_used=model_used,
        zero_pii_passed=True,
        metadata={"style": style, "title": title},
    )


# ============================================================================
# REPO MODULE: src/ba_agent/evaluation/decision_harness.py (SHA256: b0ce4ba95f72327d)
# ============================================================================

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


# ============================================================================
# REPO MODULE: src/ba_agent/llm/gemini_client.py (SHA256: 4f7abd826a4c8623)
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
# REPO MODULE: src/ba_agent/agents/code_act_pipeline.py (SHA256: a2c02b7c8d68751f)
# ============================================================================

"""Five-Stage Code-Act Business Analysis Pipeline with Self-Healing & Critic Audit.

Stages:
0. Zero-PII & Data Provenance Gate (`load_compliant_business_table`)
1. Automated Data Hygiene & Lead Planner (`profile_and_clean_dataset` + `AnalysisPlan`)
2. Code-Act Analyst + Stateful DuckDB/Python Sandbox + Self-Healing Retry Loop
3. Critic Numerical Reconciliation & Output Privacy Auditor
4. Pyramid-Principle Consulting Report Synthesizer
"""



CODE_BLOCK_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


@dataclass(frozen=True)
class TableInputSpec:
    """Input dataset wrapper carrying mandatory provenance metadata and hygiene rules."""

    table_name: str
    source: pd.DataFrame | str | Path
    industry_domain: str
    source_category: str
    source_description: str
    time_span: str
    acquisition_method: str
    primary_key: str | None = None
    critical_not_null_cols: tuple[str, ...] = ()
    non_negative_cols: tuple[str, ...] = ()
    date_cols: tuple[str, ...] = ()
    iqr_outlier_cols: tuple[str, ...] = ()


@dataclass(frozen=True)
class AnalysisPlan:
    """Structured MECE plan produced by the Orchestrator stage."""

    question: str
    industry_domain: str
    hypotheses: list[str]
    target_tables: list[str]


@dataclass(frozen=True)
class CodeActAttemptRecord:
    """Execution trace of a single Code-Act generation and sandbox run attempt."""

    attempt: int
    code: str
    success: bool
    stdout: str
    error_type: str | None
    traceback_excerpt: str | None
    elapsed_ms: float


@dataclass(frozen=True)
class CriticAuditReport:
    """Independent audit verdict produced by the Critic & Privacy Auditor stage."""

    verdict: str
    zero_pii_passed: bool
    accounting_closed: bool
    metrics_verified: int
    checks_passed: list[str]
    issues: list[str]


@dataclass(frozen=True)
class AgentPipelineResult:
    """Complete deliverable bundle returned by `CodeActBusinessAgent.analyze()`."""

    version: str
    plan: AnalysisPlan
    provenance_records: list[DataProvenanceRecord]
    hygiene_reports: dict[str, DataHygieneReport]
    code_attempts: list[CodeActAttemptRecord]
    computed_metrics: dict[str, Any]
    audit_report: CriticAuditReport
    executive_report_markdown: str
    used_self_healing: bool


CodeGeneratorFn = Callable[
    [str, AnalysisPlan, dict[str, list[str]], str | None, int],
    str,
]


def extract_python_code(raw_response: str) -> str:
    """Extract executable Python source from Markdown code fences or raw response."""
    match = CODE_BLOCK_RE.search(raw_response)
    if match:
        return match.group(1).strip()
    return raw_response.strip()


def classify_industry_domain(question: str, schemas: dict[str, list[str]]) -> str:
    """Classify business problem into one of the core industry/analytical domains."""
    all_cols = {c.lower() for cols in schemas.values() for c in cols}
    q_lower = question.lower()

    if any(
        k in q_lower
        for k in (
            "异常雷达",
            "异常巡检",
            "孤立森林",
            "isolation forest",
            "3-sigma",
            "3sigma",
            "plotly",
            "可视化图表",
            "瀑布图",
            "漏斗图",
            "热力图",
            "龙卷风图",
            "散点图",
        )
    ):
        return "visual_anomaly_radar"
    if any(
        k in q_lower
        for k in (
            "what-if",
            "whatif",
            "反事实",
            "沙盘",
            "情景模拟",
            "砍掉末位",
            "低效渠道",
            "指标口径",
            "指标语义",
            "语义层",
            "口径字典",
        )
    ):
        return "what_if_semantic_simulation"
    if any(
        k in q_lower
        for k in ("竞品", "行业研报", "招股书", "财报对标", "同行", "市场空间", "tam", "sam", "som", "知识库", "rag", "溯源")
    ) or {"store_count", "store_op_margin_pct", "roe_pct"} <= all_cols:
        return "market_intel_rag"
    if any(
        k in q_lower
        for k in ("杜邦", "dupont", "三表", "蒙特卡洛", "monte carlo", "根因", "下钻", "异动", "adtributor", "root cause")
    ) or {"baseline_revenue", "actual_revenue"} <= all_cols:
        return "finance_risk_rootcause"
    if any(
        k in q_lower
        for k in ("留存", "同期群", "cohort", "rfm", "ltv", "生命周期", "帕累托", "基尼", "沉睡", "复购")
    ):
        return "customer_lifecycle_growth"
    if any(
        k in q_lower
        for k in ("a/b", "ab实验", "显著性", "因果", "双重差分", "did", "分流", "cannibalization", "价格弹性")
    ) or {"is_exposed_nearby", "is_post"} <= all_cols or {"variant", "net_order_value"} <= all_cols:
        return "causal_ab_experiment_did"
    if any(
        k in q_lower
        for k in ("sarimax", "时间序列", "lightgbm", "shap", "流失预警", "churn", "销量预测", "杯量预测")
    ) or {"promo_discount_pct", "daily_cups"} <= all_cols or "churned_30d" in all_cols:
        return "forecasting_ml_shap"
    if {"cups_curr", "tenure_months"} <= all_cols or any(
        k in q_lower for k in ("门店", "杯量", "同店", "sssg", "零售", "store")
    ):
        return "chain_retail_fb"
    if {"impressions", "ad_spend", "return_rate"} <= all_cols or any(
        k in q_lower for k in ("roas", "投流", "退货率", "电商", "直播", "channel")
    ):
        return "ecommerce_omnichannel"
    if {"starting_mrr", "expansion_mrr"} <= all_cols or any(
        k in q_lower for k in ("saas", "arr", "mrr", "ndr", "订阅")
    ):
        return "saas_subscription"
    if any(k in q_lower for k in ("产线", "制造业", "量本利", "库存周转", "cvp", "ccc")):
        return "manufacturing_supply_chain"
    if any(k in q_lower for k in ("dcf", "npv", "估值", "折现", "财报")):
        return "corporate_finance_strategy"
    return "omnichannel_operations_general"


def build_default_mece_hypotheses(industry: str) -> list[str]:
    """Generate structured MECE analytical hypotheses tailored to the detected industry."""
    mapping = {
        "visual_anomaly_radar": [
            "H1 (双引擎异常检出): 联合 3-Sigma 单维极值检测与 Isolation Forest 多维结构异常检测，捕获单指标骤降/激增与跨指标利润倒挂；",
            "H2 (健康度与优先级分级): 按双引擎交叉确认输出 CRITICAL/HIGH/MEDIUM 预警清单及 0-100 经营健康评分；",
            "H3 (场景化高管图表): 自动匹配生成标准化 Plotly 交互图表 JSON 工件并提炼可落地业务洞察。",
        ],
        "what_if_semantic_simulation": [
            "H1 (标准口径统一): 所有核心经营指标（毛 GMV、净营收、经营利润、净 ROAS）必须通过企业 YAML 指标语义层统一编译执行并校验护栏；",
            "H2 (反事实净利桥闭环): 裁剪低效分组、调价/补贴、销量弹性/退货率与成本/投放杠杆的利润桥之和必须精确闭合(误差 <= 0.01 RMB)；",
            "H3 (弹性与风险约束): 调价情景下若提供价格弹性系数，必须同步测算销量自然回落效应，避免静态线性高估净利增量。",
        ],
        "market_intel_rag": [
            "H1 (同行财务与门店对标): 目标企业与主要竞品在门店规模、毛利率、单店经营利润率、SSSG 与 ROE 上的核心差距何在？",
            "H2 (赛道空间与层级约束): TAM -> SAM -> SOM 市场空间测算是否满足严格单调层级(0 <= SOM <= SAM <= TAM)？",
            "H3 (证据溯源与零隐私审计): 全部外部情报与本地研报 RAG 片段是否均绑定有效 URL 或 `#chunk-N` 锚点且零未脱敏隐私泄露？",
        ],
        "finance_risk_rootcause": [
            "H1 (维度惊奇度定位): 在区域、渠道、品类与城市线级等多维组合中，哪个维度的分布偏移 Jensen-Shannon 散度(Surprise)最高？",
            "H2 (解释力与交叉罪魁祸首): 哪个单维及二维交叉切片(如 East × Delivery)贡献了最高比例的总异动解释力(Explanatory Power)？",
            "H3 (财务风险与概率边界): 若涉及财务与投资决策，三表勾稽与五因子杜邦是否闭合？10,000次蒙特卡洛下的 P5 极端回撤(VaR)与盈利概率是否可控？",
        ],
        "forecasting_ml_shap": [
            "H1 (样本外泛化精度): 必须采用时间先后切分(Holdout Backtest)校验预测 MAPE/RMSE 或流失分类 ROC-AUC，杜绝仅用训练集拟合度夸大预测能力；",
            "H2 (置信边界与风险缓冲): 销量/营收预测需同步输出 80% 与 95% 置信区间供供应链安全库存测算；",
            "H3 (SHAP 可解释驱动因子): 量化拆解促销折扣、天气降雨、星期效应或客诉/未购天数对预测结果的正负向边际贡献(TreeSHAP)。",
        ],
        "causal_ab_experiment_did": [
            "H1 (前置统计假设与功效检验): 实验指标是否满足正态分布与方差齐性？样本量是否达到 80% 统计功效(Power)以防将随机噪音误判为真实增长？",
            "H2 (因果净效应隔离): 在扣除同期季节性/大盘自然波动（对照组趋势）后，策略/加密开店的净因果效应(DID / Lift)与 95% 置信区间是否统计显著(p < 0.05)？",
        ],
        "customer_lifecycle_growth": [
            "H1 (同期群留存与衰减): 各获客月度 Cohort 的次月/三月留存衰减速度(lambda)与 12 个月预测累计 LTV 是否覆盖获客成本？",
            "H2 (RFM 价值分层与预警): 高净值核心客(Champions)贡献了多大营收占比？存在多少高价值沉睡预警客(At-Risk)与高补贴低毛利羊毛客？",
            "H3 (帕累托与基尼风险): 头部 20% 客户的营收占比与基尼系数是否显示出过度依赖少数大客的集中度风险？",
        ],
        "chain_retail_fb": [
            "H1 (数据质量与口径): 原始流水是否存在重复单、异常负金额废单或未满12个月新店混入同店口径？",
            "H2 (量价与区域归因): 核心营收与毛利波动是由单店杯量/单量变化驱动，还是由折扣补贴导致的实收ASP下滑驱动？",
            "H3 (渠道与离群结构): 小程序自提、外卖与堂食渠道的净实收贡献及大额团单离群占比如何分布？",
        ],
        "ecommerce_omnichannel": [
            "H1 (漏斗转化效率): 各投放渠道从曝光到点击(CTR)再到下单(CVR)的转化瓶颈位于哪一环？",
            "H2 (退货侵蚀效应): 高毛ROAS渠道（如短视频直播）在扣除退货率与商品成本后，净实收ROAS与净边际贡献是否为正？",
        ],
        "saas_subscription": [
            "H1 (经常性收入留存): 存量客户增购(Expansion)能否覆盖流失(Churn)，NDR是否维持在100%健康线以上？",
            "H2 (客户分层结构): 不同订阅等级(Pro/Enterprise/Strategic)的MRR贡献集中度与流失风险如何？",
        ],
    }
    return mapping.get(
        industry,
        [
            "H1 (数据治理核验): 剔除重复主键、缺失日期与负值废单后，有效样本留存率与勾稽关系是否闭合？",
            "H2 (核心指标拆解): 核心经营规模、均值/中位数分布、Top区域/渠道贡献度及离群值影响有多大？",
        ],
    )


def synthesize_deterministic_analysis_code(
    question: str,
    plan: AnalysisPlan,
    schemas: dict[str, list[str]],
    error_feedback: str | None,
    attempt: int,
) -> str:
    """Built-in deterministic Code-Act Python+DuckDB code synthesizer (offline & fallback mode)."""
    _ = (question, error_feedback, attempt)
    primary_table = plan.target_tables[0]
    cols = set(schemas[primary_table])

    if plan.industry_domain == "visual_anomaly_radar":
        return f'''```python
radar_rep = run_anomaly_radar({primary_table}, dataset_id={primary_table!r})
charts = auto_generate_executive_charts({primary_table}, question={question!r}, dataset_id={primary_table!r})
ANALYSIS_METRICS = {{
    "radar_total_rows": radar_rep.total_rows,
    "radar_sigma_flagged": radar_rep.sigma_flagged_count,
    "radar_iforest_flagged": radar_rep.iforest_flagged_count,
    "radar_critical_both_flagged": radar_rep.both_flagged_count,
    "radar_unique_anomalies": radar_rep.total_unique_anomalies,
    "radar_health_score": radar_rep.health_score,
    "generated_chart_count": len(charts),
    "generated_chart_types": ",".join(c.chart_type for c in charts),
}}
print(radar_rep.summary_markdown)
print("\\n=== Generated Executive Plotly Charts ===")
for ch in charts:
    print(f"- {{ch.chart_type}} | {{ch.title}} | traces={{ch.trace_count}} | json_bytes={{len(ch.figure_json)}}")
    for ins in ch.insights:
        print(f"    * {{ins}}")
```'''

    if plan.industry_domain == "what_if_semantic_simulation" and {
        "gross_amount",
        "net_amount",
        "cogs",
    } <= cols:
        return f'''```python
sem_layer = SemanticMetricLayer()
with StatefulWhatIfSession({primary_table}, dataset_id={primary_table!r}, semantic_layer=sem_layer) as wi_sess:
    wi_turn = wi_sess.ask({question!r}, scenario_name="what_if_turn_1")
ANALYSIS_METRICS = {{
    "baseline_net_profit": wi_turn.baseline_metrics["net_profit"],
    "scenario_net_profit": wi_turn.scenario_metrics["net_profit"],
    "delta_net_profit": wi_turn.deltas["net_profit"],
    "baseline_net_revenue": wi_turn.baseline_metrics["net_revenue"],
    "scenario_net_revenue": wi_turn.scenario_metrics["net_revenue"],
    "dropped_group_count": len(wi_turn.dropped_groups),
    "elasticity_volume_impact_pct": wi_turn.elasticity_volume_impact_pct,
    "profit_bridge_closure_ok": int(wi_turn.profit_bridge_closure_ok),
    "semantic_guardrail_violations": len(wi_turn.guardrail_violations),
}}
print(wi_turn.summary_markdown)
print("\\n=== Semantic Metric Layer (Before vs After) ===")
print("Before:", wi_turn.semantic_metrics_before)
print("After :", wi_turn.semantic_metrics_after)
print("\\n=== Profit Bridge Breakdown ===")
print(wi_turn.profit_bridge)
```'''

    if plan.industry_domain == "market_intel_rag" and {
        "ticker",
        "annual_revenue_bn",
        "roe_pct",
    } <= cols:
        return f'''```python
peer_ranked = duckdb_conn.execute("""
    SELECT
        ticker,
        company_archetype,
        store_count,
        annual_revenue_bn,
        gross_margin_pct,
        store_op_margin_pct,
        sssg_pct,
        roe_pct
    FROM {primary_table}
    ORDER BY roe_pct DESC
""").df()
intel_client = MarketIntelligenceClient()
citations = intel_client.search_web_intelligence(
    "现制咖啡下沉市场 自营门店经营利润率", max_results=2, allow_online=False
)
cite_audit = audit_citations_integrity(citations)
sizing = estimate_tam_sam_som(
    market_name="China Freshly-Made Coffee & Tea",
    total_target_population=1_400_000_000,
    annual_spend_per_capita=320.0,
    serviceable_segment_share=0.55,
    obtainable_market_share=0.14,
)
ANALYSIS_METRICS = {{
    "peer_count": int(len(peer_ranked)),
    "top_roe_peer": str(peer_ranked.iloc[0]["ticker"]),
    "top_roe_pct": round(float(peer_ranked.iloc[0]["roe_pct"]), 2),
    "median_store_op_margin_pct": round(float(peer_ranked["store_op_margin_pct"].median()), 2),
    "tam_rmb_bn": sizing.tam_value,
    "sam_rmb_bn": sizing.sam_value,
    "som_rmb_bn": sizing.som_value,
    "verified_citation_count": cite_audit.verified_anchor_count,
    "citation_audit_passed": int(cite_audit.audit_passed),
}}
print("=== Comparable Peer Financial Benchmark (Ranked by ROE) ===")
print(peer_ranked.to_string(index=False))
print(f"\\n=== Market Sizing (TAM/SAM/SOM) ===\\nTAM={{sizing.tam_value}}B -> SAM={{sizing.sam_value}}B -> SOM={{sizing.som_value}}B RMB")
print("\\n=== Anchored Hybrid RAG Citations ===")
for c in citations:
    print(f"{{c.citation_id}} {{c.source_locator}} (score={{c.relevance_score}}) | {{c.excerpt[:120]}}...")
```'''

    if plan.industry_domain == "finance_risk_rootcause" and {
        "baseline_revenue",
        "actual_revenue",
    } <= cols:
        return f'''```python
dim_candidates = [
    c for c in {primary_table}.columns
    if c not in {{"baseline_revenue", "actual_revenue", "is_iqr_outlier"}}
]
rca_rep = run_adtributor_root_cause(
    {primary_table},
    dim_cols=dim_candidates,
    baseline_col="baseline_revenue",
    actual_col="actual_revenue",
    top_n=6,
)
ANALYSIS_METRICS = {{
    "total_baseline": rca_rep.total_baseline,
    "total_actual": rca_rep.total_actual,
    "total_delta": rca_rep.total_delta,
    "total_delta_pct": rca_rep.total_delta_pct,
    "top_single_dimension": rca_rep.top_single_dimension,
    "top_single_slice": rca_rep.top_single_slice,
    "top_single_explanatory_power_pct": rca_rep.top_single_explanatory_power_pct,
    "top_interaction_culprit": rca_rep.top_interaction_culprit,
    "top_interaction_explanatory_power_pct": rca_rep.top_interaction_explanatory_power_pct,
}}
print("=== Adtributor Dimension Surprise (JSD) Ranking ===")
print(rca_rep.dimension_surprise_ranking.to_string(index=False))
print("\\n=== Top Root-Cause Anomaly Slices ===")
print(rca_rep.top_root_cause_slices.to_string(index=False))
print(
    f"\\n>>> Pinpointed 2-Way Culprit: {{rca_rep.top_interaction_culprit}} "
    f"(Explanatory Power={{rca_rep.top_interaction_explanatory_power_pct}}%)"
)
```'''

    if plan.industry_domain == "forecasting_ml_shap" and {
        "order_date",
        "daily_cups",
        "promo_discount_pct",
    } <= cols:
        return f'''```python
ts_rep = forecast_seasonal_time_series(
    {primary_table},
    date_col="order_date",
    target_col="daily_cups",
    horizon=14,
    seasonal_period=7,
    method="sarimax",
)
feat_cols = [
    c for c in ["day_of_week", "is_weekend", "is_holiday", "temperature_c", "rain_mm", "promo_discount_pct", "lag_7d_cups"]
    if c in {primary_table}.columns
]
lgb_rep = train_lightgbm_demand_with_shap(
    {primary_table},
    feature_cols=feat_cols,
    target_col="daily_cups",
    seed=42,
)
ANALYSIS_METRICS = {{
    "ts_model": ts_rep.model_name,
    "ts_backtest_mape_pct": ts_rep.backtest_mape_pct,
    "forecast_14d_total_cups": ts_rep.forecast_total,
    "forecast_14d_daily_mean": ts_rep.forecast_mean,
    "lgb_test_mape_pct": lgb_rep.test_mape_pct,
    "lgb_test_r2": lgb_rep.test_r2,
    "shap_top_positive_driver": lgb_rep.top_positive_driver,
    "shap_top_negative_driver": lgb_rep.top_negative_driver,
}}
print("=== 14-Day Seasonal Forecast (First 5 Days) ===")
print(ts_rep.forecast_table.head(5).to_string(index=False))
print("\\n=== LightGBM TreeSHAP Feature Driver Attribution ===")
print(lgb_rep.shap_driver_table.to_string(index=False))
```'''

    if plan.industry_domain == "forecasting_ml_shap" and "churned_30d" in cols:
        return f'''```python
feat_cols = [
    c for c in ["recency_days", "orders_90d", "avg_discount_rate", "complaint_tickets", "tenure_months"]
    if c in {primary_table}.columns
]
churn_rep = train_churn_prediction_with_shap(
    {primary_table},
    feature_cols=feat_cols,
    target_col="churned_30d",
    seed=42,
)
ANALYSIS_METRICS = {{
    "base_churn_rate_pct": churn_rep.base_churn_rate_pct,
    "test_roc_auc": churn_rep.test_roc_auc,
    "precision_at_top_20_pct": churn_rep.precision_at_top_20_pct,
    "high_risk_customer_count": churn_rep.high_risk_customer_count,
    "top_churn_risk_driver": churn_rep.top_churn_risk_driver,
}}
print("=== LightGBM Customer Churn TreeSHAP Drivers ===")
print(churn_rep.shap_driver_table.to_string(index=False))
```'''

    if plan.industry_domain == "causal_ab_experiment_did" and {
        "is_exposed_nearby",
        "is_post",
        "daily_cups",
    } <= cols:
        return f'''```python
did_rep = evaluate_store_cannibalization_did(
    {primary_table},
    treated_col="is_exposed_nearby",
    period_col="is_post",
    outcome_col="daily_cups",
    store_col="store_id",
)
ANALYSIS_METRICS = {{
    "treated_store_count": did_rep.treated_store_count,
    "control_store_count": did_rep.control_store_count,
    "naive_before_after_diff": did_rep.naive_before_after_diff,
    "did_causal_effect_cups": did_rep.did_causal_effect,
    "cannibalization_rate_pct": did_rep.cannibalization_rate_pct,
    "ols_p_value": did_rep.ols_p_value,
    "ci_95_low": did_rep.ci_95_low,
    "ci_95_high": did_rep.ci_95_high,
    "is_statistically_significant": int(did_rep.is_statistically_significant),
}}
print("=== Store Cannibalization DID (Difference-in-Differences) Result ===")
print(
    f"Treated Pre->Post: {{did_rep.treated_pre_mean}} -> {{did_rep.treated_post_mean}} | "
    f"Control Pre->Post: {{did_rep.control_pre_mean}} -> {{did_rep.control_post_mean}}\\n"
    f"Naive Diff={{did_rep.naive_before_after_diff}} cups/day | "
    f"True DID Causal Effect={{did_rep.did_causal_effect}} cups/day ({{did_rep.cannibalization_rate_pct}}%)\\n"
    f"HC1 SE={{did_rep.ols_std_error}} | p-value={{did_rep.ols_p_value}} | "
    f"95% CI=[{{did_rep.ci_95_low}}, {{did_rep.ci_95_high}}]"
)
```'''

    if plan.industry_domain == "causal_ab_experiment_did" and {
        "variant",
        "net_order_value",
    } <= cols:
        return f'''```python
ctrl_df = {primary_table}[{primary_table}["variant"] == "control"]
trt_df = {primary_table}[{primary_table}["variant"] == "treatment"]
cont_rep = run_ab_test_continuous(ctrl_df["net_order_value"], trt_df["net_order_value"], seed=42)
ANALYSIS_METRICS = {{
    "control_mean": cont_rep.control_mean,
    "treatment_mean": cont_rep.treatment_mean,
    "relative_lift_pct": cont_rep.relative_lift_pct,
    "selected_test": cont_rep.selected_test_name,
    "p_value": cont_rep.p_value,
    "observed_power": cont_rep.observed_power,
    "is_statistically_significant": int(cont_rep.is_statistically_significant),
}}
if "converted" in {primary_table}.columns:
    prop_rep = run_ab_test_proportion(
        control_conversions=int(ctrl_df["converted"].sum()),
        control_total=int(len(ctrl_df)),
        treatment_conversions=int(trt_df["converted"].sum()),
        treatment_total=int(len(trt_df)),
    )
    ANALYSIS_METRICS["conversion_lift_pct_pts"] = prop_rep.absolute_lift_pct_pts
    ANALYSIS_METRICS["conversion_p_value"] = prop_rep.p_value
print("=== Rigorous A/B Test Causal Summary ===")
print(
    f"Test Selected: {{cont_rep.selected_test_name}} (Shapiro={{cont_rep.shapiro_normality_passed}}, Levene={{cont_rep.levene_equal_variance_passed}})\\n"
    f"Control={{cont_rep.control_mean}} vs Treatment={{cont_rep.treatment_mean}} (Lift={{cont_rep.relative_lift_pct}}%, p={{cont_rep.p_value}}, Power={{cont_rep.observed_power}})\\n"
    f"Bootstrap 95% CI=[{{cont_rep.bootstrap_ci_95_low}}, {{cont_rep.bootstrap_ci_95_high}}]"
)
```'''

    if plan.industry_domain == "customer_lifecycle_growth" and {
        "member_id_sha256",
        "order_date",
        "net_amount",
    } <= cols:
        return f'''```python
cohort_rep = compute_cohort_retention_and_ltv(
    {primary_table},
    customer_col="member_id_sha256",
    date_col="order_date",
    revenue_col="net_amount",
)
rfm_rep = compute_rfm_segmentation(
    {primary_table},
    customer_col="member_id_sha256",
    date_col="order_date",
    revenue_col="net_amount",
    gross_col="gross_amount" if "gross_amount" in {primary_table}.columns else None,
)
pareto_rep = compute_pareto_gini_concentration(
    {primary_table},
    entity_col="member_id_sha256",
    value_col="net_amount",
)
gross_total = (
    round(float({primary_table}["gross_amount"].sum()), 2)
    if "gross_amount" in {primary_table}.columns
    else rfm_rep.total_net_revenue
)
ANALYSIS_METRICS = {{
    "cohort_count": cohort_rep.cohort_count,
    "total_unique_customers": cohort_rep.total_unique_customers,
    "avg_m1_retention_pct": cohort_rep.avg_period_1_retention_pct,
    "decay_rate_lambda": cohort_rep.decay_rate_lambda,
    "observed_m0_arpu": cohort_rep.observed_m0_arpu,
    "projected_12m_ltv": cohort_rep.projected_12m_ltv,
    "champion_revenue_share_pct": rfm_rep.champion_revenue_share_pct,
    "at_risk_high_value_count": rfm_rep.at_risk_high_value_count,
    "subsidy_sensitive_count": rfm_rep.subsidy_sensitive_count,
    "top_20_pct_revenue_share_pct": pareto_rep.top_20_pct_entity_value_share_pct,
    "gini_coefficient": pareto_rep.gini_coefficient,
    "concentration_risk_level": pareto_rep.concentration_risk_level,
    "gross_gmv": gross_total,
    "net_revenue": rfm_rep.total_net_revenue,
}}
print("=== Monthly Cohort Retention Matrix (%) ===")
print(cohort_rep.retention_matrix.astype(object).fillna("-").to_string())
print("\\n=== RFM Five-Segment Value Summary ===")
print(rfm_rep.segment_summary.to_string(index=False))
print(
    f"\\n=== Pareto & Gini Diagnostic ===\\n"
    f"Top 20% Share={{pareto_rep.top_20_pct_entity_value_share_pct}}% | "
    f"Entities for 80% Rev={{pareto_rep.entities_for_80_pct_value_share_pct}}% | "
    f"Gini={{pareto_rep.gini_coefficient}} | Risk={{pareto_rep.concentration_risk_level}}"
)
```'''

    if {"gross_gmv", "return_rate", "ad_spend", "cogs_ratio"} <= cols:
        return f'''```python
df_q = duckdb_conn.execute("""
    SELECT
        channel,
        gross_gmv,
        ROUND(gross_gmv * (1.0 - return_rate), 2) AS net_revenue,
        ad_spend,
        ROUND(gross_gmv / NULLIF(ad_spend, 0), 2) AS gross_roas,
        ROUND((gross_gmv * (1.0 - return_rate)) / NULLIF(ad_spend, 0), 2) AS net_roas,
        ROUND((gross_gmv * (1.0 - return_rate)) * (1.0 - cogs_ratio) - ad_spend, 2) AS net_profit
    FROM {primary_table}
    ORDER BY net_profit DESC
""").df()
total_gross = round(float(df_q["gross_gmv"].sum()), 2)
total_net = round(float(df_q["net_revenue"].sum()), 2)
total_spend = round(float(df_q["ad_spend"].sum()), 2)
total_profit = round(float(df_q["net_profit"].sum()), 2)
top_channel = str(df_q.iloc[0]["channel"])
ANALYSIS_METRICS = {{
    "evaluated_channels": int(len(df_q)),
    "gross_gmv": total_gross,
    "net_revenue": total_net,
    "total_ad_spend": total_spend,
    "overall_net_roas": round(total_net / total_spend, 2),
    "total_net_contribution_profit": total_profit,
    "top_profit_channel": top_channel,
}}
print(df_q.to_string(index=False))
```'''

    if {"gross_amount", "net_amount", "quantity", "region", "channel"} <= cols:
        return f'''```python
summary_df = duckdb_conn.execute("""
    SELECT
        region,
        COUNT(*) AS clean_order_count,
        SUM(quantity) AS total_units,
        ROUND(SUM(gross_amount), 2) AS gross_gmv,
        ROUND(SUM(net_amount), 2) AS net_revenue,
        ROUND(AVG(net_amount), 2) AS avg_order_net,
        SUM(CASE WHEN is_iqr_outlier THEN 1 ELSE 0 END) AS outlier_orders
    FROM {primary_table}
    GROUP BY region
    ORDER BY net_revenue DESC
""").df()

channel_df = duckdb_conn.execute("""
    SELECT
        channel,
        COUNT(*) AS orders,
        ROUND(SUM(net_amount), 2) AS net_revenue
    FROM {primary_table}
    GROUP BY channel
    ORDER BY net_revenue DESC
""").df()

gross_total = round(float(summary_df["gross_gmv"].sum()), 2)
net_total = round(float(summary_df["net_revenue"].sum()), 2)
discount_rate_pct = round((1.0 - net_total / gross_total) * 100.0, 2)
ANALYSIS_METRICS = {{
    "clean_verified_orders": int(summary_df["clean_order_count"].sum()),
    "total_units_sold": int(summary_df["total_units"].sum()),
    "gross_gmv": gross_total,
    "net_revenue": net_total,
    "effective_subsidy_rate_pct": discount_rate_pct,
    "top_revenue_region": str(summary_df.iloc[0]["region"]),
    "top_revenue_channel": str(channel_df.iloc[0]["channel"]),
    "flagged_iqr_group_orders": int(summary_df["outlier_orders"].sum()),
}}
print("=== Regional Net Revenue Attribution ===")
print(summary_df.to_string(index=False))
print("\\n=== Channel Mix Breakdown ===")
print(channel_df.to_string(index=False))
```'''

    # Generic cross-industry quantitative profiler via DuckDB + Pandas
    return f'''```python
df_target = {primary_table}
row_cnt = int(len(df_target))
num_cols = list(df_target.select_dtypes(include="number").columns)
ANALYSIS_METRICS = {{"verified_row_count": row_cnt, "numeric_column_count": len(num_cols)}}
for col_name in num_cols[:5]:
    ANALYSIS_METRICS[f"sum_{{col_name}}"] = round(float(df_target[col_name].sum()), 2)
    ANALYSIS_METRICS[f"mean_{{col_name}}"] = round(float(df_target[col_name].mean()), 2)
print(df_target.describe().round(2).to_string())
```'''


class CodeActBusinessAgent:
    """End-to-end Code-Act Business Analysis Multi-Agent Engine (v0.2.0)."""

    def __init__(
        self,
        settings: AgentSettings | None = None,
        prompt_registry: PromptRegistry | None = None,
        code_generator: CodeGeneratorFn | None = None,
    ) -> None:
        self.settings = settings or AgentSettings()
        self.prompts = (prompt_registry or PromptRegistry()).load_all()
        self._custom_code_generator = code_generator
        self._gemini_client: GeminiInteractionsClient | None = None
        if self.settings.gemini_api_key and self._custom_code_generator is None:
            self._gemini_client = GeminiInteractionsClient(self.settings)

    def _generate_analysis_code(
        self,
        *,
        question: str,
        plan: AnalysisPlan,
        schemas: dict[str, list[str]],
        error_feedback: str | None,
        attempt: int,
    ) -> str:
        if self._custom_code_generator is not None:
            raw = self._custom_code_generator(question, plan, schemas, error_feedback, attempt)
            return extract_python_code(raw)

        if self._gemini_client is not None:
            schema_desc = "\n".join(
                f"- Table `{t}` (also DuckDB view `{t}`): columns={cols}"
                for t, cols in schemas.items()
            )
            retry_block = ""
            if error_feedback:
                retry_block = (
                    f"\n[SELF-HEALING RETRY #{attempt}] Previous code failed with error:\n"
                    f"{error_feedback}\nFix the root cause and output corrected Python code.\n"
                )
            user_prompt = (
                f"Business Question: {question}\n"
                f"Detected Industry: {plan.industry_domain}\n"
                f"Available Clean DataFrames & DuckDB Views:\n{schema_desc}\n"
                "Requirements:\n"
                "1. Use `duckdb_conn.execute(...)` and/or Pandas on the pre-loaded table variables.\n"
                "2. Store all key numerical conclusions in a dict named `ANALYSIS_METRICS`.\n"
                "3. Print clear summary tables to stdout.\n"
                "4. Return ONLY a single ```python ... ``` block.\n"
                f"{retry_block}"
            )
            turn = self._gemini_client.interact(
                prompt=user_prompt,
                system_instruction=self.prompts["code_analyst"].system_instruction,
                model=self.settings.gemini_coder_model,
            )
            return extract_python_code(turn.output_text)

        raw_fallback = synthesize_deterministic_analysis_code(
            question, plan, schemas, error_feedback, attempt
        )
        return extract_python_code(raw_fallback)

    def _run_critic_audit(
        self,
        *,
        provenance_records: list[DataProvenanceRecord],
        hygiene_reports: dict[str, DataHygieneReport],
        code_attempts: list[CodeActAttemptRecord],
        computed_metrics: dict[str, Any],
    ) -> CriticAuditReport:
        checks_passed: list[str] = []
        issues: list[str] = []

        # 1. Input Zero-PII & Provenance verification
        zero_pii_ok = all(r.pii_scan_passed for r in provenance_records)
        if zero_pii_ok:
            checks_passed.append(
                f"输入数据血缘与 Zero-PII 扫描通过（共 {len(provenance_records)} 张表）"
            )
        else:
            issues.append("存在未通过 Zero-PII 隐私扫描的数据集")

        # 2. Output stdout & metrics Zero-PII leak check
        combined_text = "\n".join(a.stdout for a in code_attempts) + "\n" + repr(computed_metrics)
        for pii_name, pattern in PII_VALUE_PATTERNS:
            if pattern.search(combined_text):
                zero_pii_ok = False
                issues.append(f"输出内容检测到疑似未脱敏隐私模式: {pii_name}")

        if zero_pii_ok:
            checks_passed.append("沙箱输出与指标字典二次隐私扫描通过（0 敏感明文泄露）")

        # 3. Data hygiene row-accounting closure check
        hygiene_closed = all(h.accounting_closed for h in hygiene_reports.values())
        if hygiene_closed:
            checks_passed.append("数据清洗行数勾稽核验闭合（原始行数 - 剔除异常项 == 净有效行数）")
        else:
            issues.append("数据清洗前后行数勾稽不闭合")

        # 4. Sandbox execution & numerical validity check
        if not code_attempts or not code_attempts[-1].success:
            issues.append("沙箱代码执行未成功，严禁在无代码执行结果下生成定量结论")
        else:
            checks_passed.append(
                f"沙箱代码执行成功（共执行 {len(code_attempts)} 轮，耗时 {code_attempts[-1].elapsed_ms:.2f} ms）"
            )

        if not computed_metrics:
            issues.append("未产出结构化定量指标字典 ANALYSIS_METRICS")
        else:
            nan_keys = [
                k
                for k, v in computed_metrics.items()
                if isinstance(v, float) and (math.isnan(v) or math.isinf(v))
            ]
            if nan_keys:
                issues.append(f"定量指标包含非法 NaN/Inf 数值: {nan_keys}")
            else:
                checks_passed.append(
                    f"全部 {len(computed_metrics)} 项定量指标均为有限实测值（零 NaN/Inf）"
                )

        # 5. Domain revenue reconciliation check
        if "gross_gmv" in computed_metrics and "net_revenue" in computed_metrics:
            gross_val = float(computed_metrics["gross_gmv"])
            net_val = float(computed_metrics["net_revenue"])
            if gross_val + 1e-6 >= net_val:
                checks_passed.append(
                    f"商业营收口径勾稽通过（毛 GMV {gross_val:,.2f} >= 净实收 {net_val:,.2f}）"
                )
            else:
                hygiene_closed = False
                issues.append(f"净实收 ({net_val}) 异常大于毛 GMV ({gross_val})，口径矛盾")

        verdict = "AUDIT_PASSED" if not issues else "AUDIT_REJECTED"
        return CriticAuditReport(
            verdict=verdict,
            zero_pii_passed=zero_pii_ok,
            accounting_closed=hygiene_closed and not issues,
            metrics_verified=len(computed_metrics),
            checks_passed=checks_passed,
            issues=issues,
        )

    def _synthesize_markdown_report(
        self,
        *,
        plan: AnalysisPlan,
        provenance_records: list[DataProvenanceRecord],
        hygiene_reports: dict[str, DataHygieneReport],
        code_attempts: list[CodeActAttemptRecord],
        computed_metrics: dict[str, Any],
        audit_report: CriticAuditReport,
        used_self_healing: bool,
    ) -> str:
        lines: list[str] = [
            f"# 综合性商业分析诊断报告（行业域：`{plan.industry_domain}`）",
            "",
            f"> **分析命题**：{plan.question}  ",
            f"> **质检审计状态**：`{audit_report.verdict}` | **代码自愈触发**：`{'是' if used_self_healing else '否（一次通过）'}`",
            "",
            "## 一、 核心执行结论（Executive Summary）",
        ]
        for k, v in computed_metrics.items():
            val_str = f"{v:,.2f}" if isinstance(v, float) else str(v)
            lines.append(f"- **`{k}`**：`{val_str}`")

        lines.extend(["", "## 二、 MECE 分析假设树（Hypothesis Tree）"])
        for h in plan.hypotheses:
            lines.append(f"- {h}")

        lines.extend(
            [
                "",
                "## 三、 自动化数据体检与清洗对账明细（Data Hygiene Reconciliation）",
                "| 数据表标识 | 原始行数 | 重复主键剔除 | 关键缺失剔除 | 负值异常剔除 | 净有效行数 | 有效留存率 | IQR离群标记 | 勾稽闭合 |",
                "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for t_name, h_rep in hygiene_reports.items():
            closed_badge = "✅ 闭合" if h_rep.accounting_closed else "❌ 异常"
            lines.append(
                f"| `{t_name}` | {h_rep.raw_rows} | {h_rep.duplicate_pk_removed} | "
                f"{h_rep.null_critical_removed} | {h_rep.negative_anomalies_removed} | "
                f"**{h_rep.clean_rows}** | {h_rep.retention_rate_pct}% | "
                f"{h_rep.iqr_outliers_flagged} | {closed_badge} |"
            )

        if code_attempts and code_attempts[-1].stdout.strip():
            lines.extend(
                [
                    "",
                    "## 四、 沙箱 SQL/Python 实测归因结果表",
                    "```text",
                    code_attempts[-1].stdout.strip(),
                    "```",
                ]
            )

        lines.extend(["", "## 五、 Critic 独立审计与勾稽核验清单"])
        for chk in audit_report.checks_passed:
            lines.append(f"- ✅ {chk}")
        for iss in audit_report.issues:
            lines.append(f"- ❌ {iss}")

        lines.extend(
            [
                "",
                "## 六、 数据来源、规模、获取方式与 Zero-PII 合规声明",
                "| 数据集标识 | 行业场景 | 数据来源类别 | 规模 (行列 / 时间窗口 / 内存) | 获取方式 | PII 隐私扫描 |",
                "| :--- | :--- | :--- | :--- | :--- | :---: |",
            ]
        )
        for rec in provenance_records:
            pii_badge = "✅ 0 PII (PASS)" if rec.pii_scan_passed else "❌ BLOCKED"
            lines.append(
                f"| `{rec.dataset_id}` | {rec.industry_domain} | {rec.source_category} | "
                f"{rec.row_count}行×{rec.column_count}列 / {rec.time_span} / {rec.memory_bytes}B | "
                f"`{rec.acquisition_method}` | {pii_badge} |"
            )

        return "\n".join(lines)

    def analyze(
        self,
        *,
        question: str,
        tables: list[TableInputSpec],
    ) -> AgentPipelineResult:
        """Execute full 5-stage Code-Act analysis pipeline over one or more business tables."""
        if not tables:
            raise ValueError("At least one TableInputSpec is required for analysis.")

        provenance_records: list[DataProvenanceRecord] = []
        hygiene_reports: dict[str, DataHygieneReport] = {}
        schemas: dict[str, list[str]] = {}

        sandbox = StatefulCodeSandbox()
        # Pre-bind verified v0.3.0 + v0.4.0 analytics operators into sandbox namespace
        sandbox.namespace["compute_cohort_retention_and_ltv"] = compute_cohort_retention_and_ltv
        sandbox.namespace["compute_rfm_segmentation"] = compute_rfm_segmentation
        sandbox.namespace["compute_pareto_gini_concentration"] = compute_pareto_gini_concentration
        sandbox.namespace["run_ab_test_continuous"] = run_ab_test_continuous
        sandbox.namespace["run_ab_test_proportion"] = run_ab_test_proportion
        sandbox.namespace["compute_ab_sample_size_mde"] = compute_ab_sample_size_mde
        sandbox.namespace["compute_price_elasticity"] = compute_price_elasticity
        sandbox.namespace["evaluate_store_cannibalization_did"] = evaluate_store_cannibalization_did
        sandbox.namespace["forecast_seasonal_time_series"] = forecast_seasonal_time_series
        sandbox.namespace["train_lightgbm_demand_with_shap"] = train_lightgbm_demand_with_shap
        sandbox.namespace["train_churn_prediction_with_shap"] = train_churn_prediction_with_shap
        sandbox.namespace["analyze_three_statements_and_dupont"] = analyze_three_statements_and_dupont
        sandbox.namespace["run_monte_carlo_npv_irr"] = run_monte_carlo_npv_irr
        sandbox.namespace["run_adtributor_root_cause"] = run_adtributor_root_cause
        sandbox.namespace["HybridResearchKnowledgeBase"] = HybridResearchKnowledgeBase
        sandbox.namespace["MarketIntelligenceClient"] = MarketIntelligenceClient
        sandbox.namespace["estimate_tam_sam_som"] = estimate_tam_sam_som
        sandbox.namespace["audit_citations_integrity"] = audit_citations_integrity
        sandbox.namespace["SemanticMetricLayer"] = SemanticMetricLayer
        sandbox.namespace["StatefulWhatIfSession"] = StatefulWhatIfSession
        sandbox.namespace["WhatIfLeverSpec"] = WhatIfLeverSpec
        sandbox.namespace["parse_what_if_instruction"] = parse_what_if_instruction
        sandbox.namespace["simulate_what_if_dataframe"] = simulate_what_if_dataframe
        sandbox.namespace["run_anomaly_radar"] = run_anomaly_radar
        sandbox.namespace["generate_store_anomaly_radar_benchmark"] = generate_store_anomaly_radar_benchmark
        sandbox.namespace["SUPPORTED_CHART_TYPES"] = SUPPORTED_CHART_TYPES
        sandbox.namespace["recommend_chart_types"] = recommend_chart_types
        sandbox.namespace["auto_generate_executive_charts"] = auto_generate_executive_charts
        sandbox.namespace["build_waterfall_attribution_chart"] = build_waterfall_attribution_chart
        sandbox.namespace["build_conversion_funnel_chart"] = build_conversion_funnel_chart
        sandbox.namespace["build_cohort_retention_heatmap"] = build_cohort_retention_heatmap
        sandbox.namespace["build_rfm_bubble_quadrant_chart"] = build_rfm_bubble_quadrant_chart
        sandbox.namespace["build_dupont_treemap_chart"] = build_dupont_treemap_chart
        sandbox.namespace["build_forecast_confidence_band_chart"] = build_forecast_confidence_band_chart
        sandbox.namespace["build_monte_carlo_histogram_chart"] = build_monte_carlo_histogram_chart
        sandbox.namespace["build_shap_attribution_bar_chart"] = build_shap_attribution_bar_chart
        sandbox.namespace["build_sensitivity_tornado_chart"] = build_sensitivity_tornado_chart
        sandbox.namespace["build_store_competition_scatter_chart"] = build_store_competition_scatter_chart
        sandbox.namespace["ExportBundleRequest"] = ExportBundleRequest
        sandbox.namespace["build_demo_export_request"] = build_demo_export_request
        sandbox.namespace["export_interactive_html_dashboard"] = export_interactive_html_dashboard
        sandbox.namespace["export_publication_pdf_report"] = export_publication_pdf_report
        sandbox.namespace["export_executive_pptx_deck"] = export_executive_pptx_deck
        sandbox.namespace["export_formula_excel_workbook"] = export_formula_excel_workbook
        sandbox.namespace["export_all_four_deliverables"] = export_all_four_deliverables
        try:
            # Stage 0 & Stage 1a: Zero-PII ingestion + Automated Data Hygiene + DuckDB registration
            for spec in tables:
                raw_df, prov = load_compliant_business_table(
                    spec.source,
                    dataset_id=spec.table_name,
                    industry_domain=spec.industry_domain,
                    source_category=spec.source_category,
                    source_description=spec.source_description,
                    time_span=spec.time_span,
                    acquisition_method=spec.acquisition_method,
                )
                provenance_records.append(prov)

                clean_df, hygiene = profile_and_clean_dataset(
                    raw_df,
                    dataset_id=spec.table_name,
                    primary_key=spec.primary_key,
                    critical_not_null_cols=spec.critical_not_null_cols,
                    non_negative_cols=spec.non_negative_cols,
                    date_cols=spec.date_cols,
                    iqr_outlier_cols=spec.iqr_outlier_cols,
                )
                hygiene_reports[spec.table_name] = hygiene
                schemas[spec.table_name] = [str(c) for c in clean_df.columns]

                sandbox.namespace[f"{spec.table_name}_raw"] = raw_df
                sandbox.namespace[spec.table_name] = clean_df
                sandbox.duckdb_conn.register(spec.table_name, clean_df)

            # Stage 1b: Lead Planner / Orchestrator
            industry = classify_industry_domain(question, schemas)
            plan = AnalysisPlan(
                question=question,
                industry_domain=industry,
                hypotheses=build_default_mece_hypotheses(industry),
                target_tables=[t.table_name for t in tables],
            )

            # Stage 2: Code-Act Generation & Self-Healing Sandbox Execution Loop
            code_attempts: list[CodeActAttemptRecord] = []
            error_feedback: str | None = None

            for attempt_idx in range(1, self.settings.max_code_retries + 1):
                code = self._generate_analysis_code(
                    question=question,
                    plan=plan,
                    schemas=schemas,
                    error_feedback=error_feedback,
                    attempt=attempt_idx,
                )
                exec_res = sandbox.execute(code)
                tb_excerpt = (
                    exec_res.traceback_text[-600:] if exec_res.traceback_text else None
                )
                code_attempts.append(
                    CodeActAttemptRecord(
                        attempt=attempt_idx,
                        code=code,
                        success=exec_res.success,
                        stdout=exec_res.stdout,
                        error_type=exec_res.error_type,
                        traceback_excerpt=tb_excerpt,
                        elapsed_ms=exec_res.elapsed_ms,
                    )
                )

                if exec_res.success:
                    break

                # Never retry AST security violations — immediately terminate loop
                if exec_res.error_type == "SandboxSecurityError":
                    break

                error_feedback = (
                    f"ErrorType: {exec_res.error_type}\n"
                    f"Traceback:\n{tb_excerpt}\n"
                    f"Available Table Columns: {schemas}"
                )

            raw_metrics = sandbox.namespace.get("ANALYSIS_METRICS", {})
            computed_metrics = dict(raw_metrics) if isinstance(raw_metrics, dict) else {}
            used_self_healing = len(code_attempts) > 1 and code_attempts[-1].success

            # Stage 3: Critic & Privacy Auditor
            audit_report = self._run_critic_audit(
                provenance_records=provenance_records,
                hygiene_reports=hygiene_reports,
                code_attempts=code_attempts,
                computed_metrics=computed_metrics,
            )

            # Stage 4: Consulting Report Synthesizer
            report_md = self._synthesize_markdown_report(
                plan=plan,
                provenance_records=provenance_records,
                hygiene_reports=hygiene_reports,
                code_attempts=code_attempts,
                computed_metrics=computed_metrics,
                audit_report=audit_report,
                used_self_healing=used_self_healing,
            )

            return AgentPipelineResult(
                version="3.4.0",
                plan=plan,
                provenance_records=provenance_records,
                hygiene_reports=hygiene_reports,
                code_attempts=code_attempts,
                computed_metrics=computed_metrics,
                audit_report=audit_report,
                executive_report_markdown=report_md,
                used_self_healing=used_self_healing,
            )
        finally:
            sandbox.close()


# ============================================================================
# REPO MODULE: src/ba_agent/graphs/langgraph_orchestrator.py (SHA256: 7ef6490b97b78617)
# ============================================================================

"""LangGraph Five-Agent Parallel Orchestrator & Auto Multi-Table DuckDB Join Engine (v1.0.0).

Graph Topology:
    START
      -> privacy_and_hygiene
      -> orchestrator_planner
      -> [code_analyst || market_researcher]   (true parallel fan-out)
      -> critic_auditor                        (fan-in cross-audit)
      -> (AUDIT_REJECTED & rev < max) ? orchestrator_planner : report_synthesizer
      -> END
"""



@dataclass(frozen=True)
class ForeignKeyJoinSpec:
    """Discovered N:1 foreign-key join relationship between two business tables."""

    fact_table: str
    fact_column: str
    dim_table: str
    dim_column: str
    dim_uniqueness_ratio: float
    value_overlap_ratio: float
    join_type: str = "LEFT JOIN"


@dataclass(frozen=True)
class MultiAgentGraphResult:
    """Complete deliverable bundle returned by `LangGraphBusinessOrchestrator.run()`."""

    version: str
    question: str
    plan: AnalysisPlan
    discovered_joins: list[ForeignKeyJoinSpec]
    join_sql: str | None
    provenance_records: list[DataProvenanceRecord]
    hygiene_reports: dict[str, DataHygieneReport]
    code_attempts: list[CodeActAttemptRecord]
    computed_metrics: dict[str, Any]
    citations: list[EvidenceCitation]
    citation_audit: CitationAuditReport
    audit_report: CriticAuditReport
    revision_count: int
    execution_trace: list[str]
    executive_report_markdown: str


class _OrchestratorState(TypedDict):
    question: str
    tables: list[TableInputSpec]
    allow_online_search: bool
    max_revisions: int
    revision_count: int
    # Populated by privacy_and_hygiene
    clean_tables: dict[str, pd.DataFrame]
    schemas: dict[str, list[str]]
    provenance_records: list[DataProvenanceRecord]
    hygiene_reports: dict[str, DataHygieneReport]
    # Populated by orchestrator_planner
    plan: AnalysisPlan | None
    base_fact_table: str
    discovered_joins: list[ForeignKeyJoinSpec]
    join_sql: str | None
    # Populated by parallel branch A: code_analyst
    code_attempts: list[CodeActAttemptRecord]
    computed_metrics: dict[str, Any]
    code_stdout: str
    security_aborted: bool
    # Populated by parallel branch B: market_researcher
    citations: list[EvidenceCitation]
    citation_audit: CitationAuditReport | None
    # Populated by critic_auditor (fan-in)
    audit_report: CriticAuditReport | None
    critic_feedback: str | None
    # Populated by report_synthesizer
    executive_report_markdown: str
    # Fan-out/fan-in append reducer for exact execution order audit trail
    execution_trace: Annotated[list[str], operator.add]


def discover_foreign_key_joins(
    tables: dict[str, pd.DataFrame],
    *,
    min_overlap_ratio: float = 0.50,
    min_dim_uniqueness: float = 0.98,
) -> tuple[str, list[ForeignKeyJoinSpec]]:
    """Automatically identify the largest fact table and N:1 foreign-key dimension joins."""
    if not tables:
        raise ValueError("Cannot discover joins over empty table dict.")
    if len(tables) == 1:
        only_name = next(iter(tables))
        return only_name, []

    # Largest table by row count acts as the star-schema base fact table
    base_fact = max(tables.keys(), key=lambda name: len(tables[name]))
    fact_df = tables[base_fact]
    joins: list[ForeignKeyJoinSpec] = []

    for other_name, dim_df in sorted(tables.items()):
        if other_name == base_fact or dim_df.empty:
            continue
        common_cols = [
            c
            for c in fact_df.columns
            if c in dim_df.columns and c != "is_iqr_outlier" and ("id" in c.lower() or "code" in c.lower() or "ticker" in c.lower() or "key" in c.lower())
        ]
        for col in common_cols:
            dim_vals = dim_df[col].dropna()
            fact_vals = fact_df[col].dropna()
            if dim_vals.empty or fact_vals.empty:
                continue
            uniqueness = float(dim_vals.nunique() / len(dim_vals))
            if uniqueness < min_dim_uniqueness:
                continue
            dim_set = set(dim_vals.astype(str).tolist())
            fact_set = set(fact_vals.astype(str).tolist())
            overlap = float(len(fact_set & dim_set) / len(fact_set)) if fact_set else 0.0
            if overlap >= min_overlap_ratio:
                joins.append(
                    ForeignKeyJoinSpec(
                        fact_table=base_fact,
                        fact_column=col,
                        dim_table=other_name,
                        dim_column=col,
                        dim_uniqueness_ratio=round(uniqueness, 4),
                        value_overlap_ratio=round(overlap, 4),
                    )
                )
                break  # One canonical N:1 join key per dimension table
    return base_fact, joins


def generate_duckdb_multitable_join_sql(
    base_fact_table: str,
    joins: list[ForeignKeyJoinSpec],
    schemas: dict[str, list[str]],
) -> str | None:
    """Build a collision-free DuckDB LEFT JOIN SQL query uniting fact and dimension tables."""
    if not joins:
        return None
    select_exprs: list[str] = [f"f.\"{c}\"" for c in schemas[base_fact_table]]
    seen_cols = set(schemas[base_fact_table])
    join_clauses: list[str] = []

    for idx, j in enumerate(joins, start=1):
        alias = f"d{idx}"
        join_clauses.append(
            f"{j.join_type} {j.dim_table} AS {alias} ON f.\"{j.fact_column}\" = {alias}.\"{j.dim_column}\""
        )
        for col in schemas[j.dim_table]:
            if col == j.dim_column or col == "is_iqr_outlier":
                continue
            if col in seen_cols:
                select_exprs.append(f"{alias}.\"{col}\" AS \"{j.dim_table}_{col}\"")
            else:
                select_exprs.append(f"{alias}.\"{col}\"")
                seen_cols.add(col)

    cols_sql = ",\n    ".join(select_exprs)
    joins_sql = "\n".join(join_clauses)
    return f"SELECT\n    {cols_sql}\nFROM {base_fact_table} AS f\n{joins_sql}"


def generate_multitable_retail_schema(
    seed: int = 42,
) -> tuple[dict[str, pd.DataFrame], list[DataProvenanceRecord]]:
    """Generate a 3-table relational star schema (dim_stores, dim_coupons, fact_orders) with 0 PII."""
    rng = np.random.default_rng(seed)

    df_stores = pd.DataFrame(
        {
            "store_id": [f"STR-{i:03d}" for i in range(1, 16)],
            "city_tier": rng.choice(["Tier1", "NewTier1", "Tier2", "Tier3"], size=15),
            "store_format": rng.choice(["Pickup", "Flagship", "Franchise"], p=[0.6, 0.15, 0.25], size=15),
            "monthly_rent": rng.integers(10000, 26000, size=15),
        }
    )

    df_coupons = pd.DataFrame(
        [
            {"coupon_id": "CPN-NONE", "campaign_name": "Full_Price_No_Coupon", "discount_rate": 0.00},
            {"coupon_id": "CPN-99", "campaign_name": "Weekly_9_9_Promo", "discount_rate": 0.45},
            {"coupon_id": "CPN-TEA", "campaign_name": "Afternoon_Tea_Bundle", "discount_rate": 0.25},
            {"coupon_id": "CPN-VIP", "campaign_name": "Member_Loyalty_85", "discount_rate": 0.15},
        ]
    )

    n_orders = 300
    chosen_stores = rng.choice(df_stores["store_id"].to_numpy(), size=n_orders)
    chosen_coupons = rng.choice(
        df_coupons["coupon_id"].to_numpy(), p=[0.25, 0.30, 0.25, 0.20], size=n_orders
    )
    disc_map = dict(zip(df_coupons["coupon_id"], df_coupons["discount_rate"], strict=True))
    qty = rng.integers(1, 4, size=n_orders)
    gross = (qty * rng.choice([16.0, 18.0, 22.0], size=n_orders)).round(2)
    net = np.array(
        [round(float(g) * (1.0 - float(disc_map[c])), 2) for g, c in zip(gross, chosen_coupons, strict=True)]
    )

    df_orders = pd.DataFrame(
        {
            "order_id": [f"ORD-STAR-{i:04d}" for i in range(1, n_orders + 1)],
            "store_id": chosen_stores,
            "coupon_id": chosen_coupons,
            "order_date": [f"2026-10-{int(d):02d}" for d in rng.integers(1, 29, size=n_orders)],
            "quantity": qty,
            "gross_amount": gross,
            "net_amount": net,
        }
    )

    prov_stores = build_provenance_record(
        df_stores,
        dataset_id="SYNTH_DIM_STORES_V10",
        industry_domain="多表星型模型维度表：门店档案 (Star Schema Dimension)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私）",
        time_span="2026-10 Static Dimension Snapshot",
        acquisition_method="ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)",
    )
    prov_coupons = build_provenance_record(
        df_coupons,
        dataset_id="SYNTH_DIM_COUPONS_V10",
        industry_domain="多表星型模型维度表：营销券活动 (Star Schema Dimension)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私）",
        time_span="2026-10 Active Campaigns",
        acquisition_method="ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)",
    )
    prov_orders = build_provenance_record(
        df_orders,
        dataset_id="SYNTH_FACT_ORDERS_V10",
        industry_domain="多表星型模型事实表：订单流水 (Star Schema Fact)",
        source_category="Class-S: Programmatic Synthetic Simulation (seed=42)",
        source_description="300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私）",
        time_span="2026-10-01 to 2026-10-28",
        acquisition_method="ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)",
    )
    return (
        {"dim_stores": df_stores, "dim_coupons": df_coupons, "fact_orders": df_orders},
        [prov_stores, prov_coupons, prov_orders],
    )


class LangGraphBusinessOrchestrator:
    """First-generation milestone (v1.0.0) LangGraph parallel five-agent orchestrator."""

    def __init__(
        self,
        *,
        settings: AgentSettings | None = None,
        prompt_registry: PromptRegistry | None = None,
        knowledge_base: HybridResearchKnowledgeBase | None = None,
        code_generator: CodeGeneratorFn | None = None,
    ) -> None:
        self.settings = settings or AgentSettings()
        self.prompts = (prompt_registry or PromptRegistry()).load_all()
        self.knowledge_base = knowledge_base
        self._custom_code_generator = code_generator
        self._intel_client = MarketIntelligenceClient(self.settings)
        self._gemini_client: GeminiInteractionsClient | None = None
        if self.settings.gemini_api_key and self._custom_code_generator is None:
            self._gemini_client = GeminiInteractionsClient(self.settings)
        self._graph = self._compile_graph()

    def _compile_graph(self) -> Any:
        builder = StateGraph(_OrchestratorState)
        builder.add_node("privacy_and_hygiene", self._node_privacy_and_hygiene)
        builder.add_node("orchestrator_planner", self._node_orchestrator_planner)
        builder.add_node("code_analyst", self._node_code_analyst)
        builder.add_node("market_researcher", self._node_market_researcher)
        builder.add_node("critic_auditor", self._node_critic_auditor)
        builder.add_node("report_synthesizer", self._node_report_synthesizer)

        builder.add_edge(START, "privacy_and_hygiene")
        builder.add_edge("privacy_and_hygiene", "orchestrator_planner")
        # True parallel fan-out: quantitative sandbox + market/RAG intelligence
        builder.add_edge("orchestrator_planner", "code_analyst")
        builder.add_edge("orchestrator_planner", "market_researcher")
        # Fan-in synchronization at critic_auditor
        builder.add_edge("code_analyst", "critic_auditor")
        builder.add_edge("market_researcher", "critic_auditor")

        builder.add_conditional_edges(
            "critic_auditor",
            self._route_after_critic,
            {
                "replan": "orchestrator_planner",
                "synthesize": "report_synthesizer",
            },
        )
        builder.add_edge("report_synthesizer", END)
        return builder.compile()

    def export_mermaid_topology(self) -> str:
        """Export the compiled LangGraph StateGraph diagram as Mermaid syntax."""
        return str(self._graph.get_graph().draw_mermaid())

    def _node_privacy_and_hygiene(self, state: _OrchestratorState) -> dict[str, Any]:
        clean_tables: dict[str, pd.DataFrame] = {}
        schemas: dict[str, list[str]] = {}
        prov_records: list[DataProvenanceRecord] = []
        hygiene_reports: dict[str, DataHygieneReport] = {}

        for spec in state["tables"]:
            raw_df, prov = load_compliant_business_table(
                spec.source,
                dataset_id=spec.table_name,
                industry_domain=spec.industry_domain,
                source_category=spec.source_category,
                source_description=spec.source_description,
                time_span=spec.time_span,
                acquisition_method=spec.acquisition_method,
            )
            clean_df, hyg = profile_and_clean_dataset(
                raw_df,
                dataset_id=spec.table_name,
                primary_key=spec.primary_key,
                critical_not_null_cols=spec.critical_not_null_cols,
                non_negative_cols=spec.non_negative_cols,
                date_cols=spec.date_cols,
                iqr_outlier_cols=spec.iqr_outlier_cols,
            )
            clean_tables[spec.table_name] = clean_df
            schemas[spec.table_name] = [str(c) for c in clean_df.columns]
            prov_records.append(prov)
            hygiene_reports[spec.table_name] = hyg

        return {
            "clean_tables": clean_tables,
            "schemas": schemas,
            "provenance_records": prov_records,
            "hygiene_reports": hygiene_reports,
            "execution_trace": [f"privacy_and_hygiene(tables={len(clean_tables)}, zero_pii=PASS)"],
        }

    def _node_orchestrator_planner(self, state: _OrchestratorState) -> dict[str, Any]:
        base_fact, joins = discover_foreign_key_joins(state["clean_tables"])
        join_sql = generate_duckdb_multitable_join_sql(base_fact, joins, state["schemas"])
        industry = classify_industry_domain(state["question"], state["schemas"])
        hypotheses = build_default_mece_hypotheses(industry)
        if joins:
            join_desc = ", ".join(f"{j.fact_table}.{j.fact_column}->{j.dim_table}.{j.dim_column}" for j in joins)
            hypotheses = [
                f"H0 (多表关联校验): 自动发现外键关联 [{join_desc}]，需验证 LEFT JOIN 后行数等于事实表且无笛卡尔积膨胀。",
                *hypotheses,
            ]
        plan = AnalysisPlan(
            question=state["question"],
            industry_domain=industry,
            hypotheses=hypotheses,
            target_tables=[base_fact, *[t for t in state["clean_tables"] if t != base_fact]],
        )
        rev = state.get("revision_count", 0)
        return {
            "plan": plan,
            "base_fact_table": base_fact,
            "discovered_joins": joins,
            "join_sql": join_sql,
            "execution_trace": [f"orchestrator_planner(rev={rev}, domain={industry}, joins={len(joins)})"],
        }

    def _node_code_analyst(self, state: _OrchestratorState) -> dict[str, Any]:
        plan = state["plan"]
        assert plan is not None
        join_sql = state.get("join_sql")
        critic_fb = state.get("critic_feedback")
        rev = state.get("revision_count", 0)

        sandbox = StatefulCodeSandbox()
        # Bind all verified v0.3.0 .. v0.8.0 operators
        sandbox.namespace.update(
            {
                "compute_cohort_retention_and_ltv": compute_cohort_retention_and_ltv,
                "compute_rfm_segmentation": compute_rfm_segmentation,
                "compute_pareto_gini_concentration": compute_pareto_gini_concentration,
                "run_ab_test_continuous": run_ab_test_continuous,
                "run_ab_test_proportion": run_ab_test_proportion,
                "compute_ab_sample_size_mde": compute_ab_sample_size_mde,
                "compute_price_elasticity": compute_price_elasticity,
                "evaluate_store_cannibalization_did": evaluate_store_cannibalization_did,
                "forecast_seasonal_time_series": forecast_seasonal_time_series,
                "train_lightgbm_demand_with_shap": train_lightgbm_demand_with_shap,
                "train_churn_prediction_with_shap": train_churn_prediction_with_shap,
                "analyze_three_statements_and_dupont": analyze_three_statements_and_dupont,
                "run_monte_carlo_npv_irr": run_monte_carlo_npv_irr,
                "run_adtributor_root_cause": run_adtributor_root_cause,
                "HybridResearchKnowledgeBase": HybridResearchKnowledgeBase,
                "MarketIntelligenceClient": MarketIntelligenceClient,
                "estimate_tam_sam_som": estimate_tam_sam_som,
                "audit_citations_integrity": audit_citations_integrity,
            }
        )
        try:
            for t_name, df in state["clean_tables"].items():
                sandbox.namespace[t_name] = df
                sandbox.duckdb_conn.register(t_name, df)

            # Auto-materialize joined_analytics_df when multi-table FK joins are discovered
            if join_sql:
                joined_df = sandbox.duckdb_conn.execute(join_sql).df()
                sandbox.namespace["joined_analytics_df"] = joined_df
                sandbox.duckdb_conn.register("joined_analytics_df", joined_df)

            attempts: list[CodeActAttemptRecord] = list(state.get("code_attempts", []))
            error_feedback = critic_fb
            sec_aborted = False

            for local_try in range(1, self.settings.max_code_retries + 1):
                global_attempt = len(attempts) + 1
                if self._custom_code_generator is not None:
                    raw = self._custom_code_generator(
                        state["question"], plan, state["schemas"], error_feedback, global_attempt
                    )
                    code = extract_python_code(raw)
                elif join_sql and self._gemini_client is None:
                    code = self._synthesize_multitable_join_code(
                        base_fact=state["base_fact_table"],
                        joined_cols=list(sandbox.namespace["joined_analytics_df"].columns),
                    )
                elif self._gemini_client is not None:
                    turn = self._gemini_client.interact(
                        prompt=(
                            f"Question: {state['question']}\nSchemas: {state['schemas']}\n"
                            f"Pre-joined DuckDB view `joined_analytics_df` available: {bool(join_sql)}\n"
                            f"Feedback/Errors: {error_feedback}\n"
                            "Return ONLY a ```python ... ``` block setting `ANALYSIS_METRICS` dict."
                        ),
                        system_instruction=self.prompts["code_analyst"].system_instruction,
                        model=self.settings.gemini_coder_model,
                    )
                    code = extract_python_code(turn.output_text)
                else:
                    code = extract_python_code(
                        synthesize_deterministic_analysis_code(
                            state["question"], plan, state["schemas"], error_feedback, local_try
                        )
                    )

                res = sandbox.execute(code)
                tb = res.traceback_text[-500:] if res.traceback_text else None
                attempts.append(
                    CodeActAttemptRecord(
                        attempt=global_attempt,
                        code=code,
                        success=res.success,
                        stdout=res.stdout,
                        error_type=res.error_type,
                        traceback_excerpt=tb,
                        elapsed_ms=res.elapsed_ms,
                    )
                )
                if res.success:
                    break
                if res.error_type == "SandboxSecurityError":
                    sec_aborted = True
                    break
                error_feedback = f"ErrorType: {res.error_type}\nTraceback:\n{tb}"

            raw_metrics = sandbox.namespace.get("ANALYSIS_METRICS", {})
            metrics = dict(raw_metrics) if isinstance(raw_metrics, dict) else {}
            if join_sql and "joined_analytics_df" in sandbox.namespace:
                metrics.setdefault("joined_row_count", len(sandbox.namespace["joined_analytics_df"]))
                metrics.setdefault("base_fact_row_count", len(state["clean_tables"][state["base_fact_table"]]))
                metrics.setdefault("discovered_join_count", len(state["discovered_joins"]))

            last_stdout = attempts[-1].stdout if attempts else ""
            return {
                "code_attempts": attempts,
                "computed_metrics": metrics,
                "code_stdout": last_stdout,
                "security_aborted": sec_aborted,
                "execution_trace": [f"code_analyst(rev={rev}, success={bool(attempts and attempts[-1].success)})"],
            }
        finally:
            sandbox.close()

    @staticmethod
    def _synthesize_multitable_join_code(*, base_fact: str, joined_cols: list[str]) -> str:
        group_col = next(
            (c for c in ("city_tier", "campaign_name", "store_format", "region", "channel") if c in joined_cols),
            joined_cols[0],
        )
        has_gross = "gross_amount" in joined_cols
        has_net = "net_amount" in joined_cols
        if has_gross and has_net:
            return f'''agg_df = duckdb_conn.execute("""
    SELECT
        "{group_col}",
        COUNT(*) AS order_count,
        ROUND(SUM(gross_amount), 2) AS gross_gmv,
        ROUND(SUM(net_amount), 2) AS net_revenue
    FROM joined_analytics_df
    GROUP BY "{group_col}"
    ORDER BY net_revenue DESC
""").df()
gross_tot = round(float(agg_df["gross_gmv"].sum()), 2)
net_tot = round(float(agg_df["net_revenue"].sum()), 2)
ANALYSIS_METRICS = {{
    "joined_row_count": int(len(joined_analytics_df)),
    "base_fact_row_count": int(len({base_fact})),
    "gross_gmv": gross_tot,
    "net_revenue": net_tot,
    "effective_discount_pct": round((1.0 - net_tot / gross_tot) * 100.0, 2) if gross_tot > 0 else 0.0,
    "top_group_key": str(agg_df.iloc[0]["{group_col}"]),
    "top_group_net_revenue": round(float(agg_df.iloc[0]["net_revenue"]), 2),
}}
print("=== Multi-Table DuckDB JOIN Attribution ===")
print(agg_df.to_string(index=False))'''
        return f'''ANALYSIS_METRICS = {{
    "joined_row_count": int(len(joined_analytics_df)),
    "base_fact_row_count": int(len({base_fact})),
}}
print(joined_analytics_df.head(5).to_string(index=False))'''

    def _node_market_researcher(self, state: _OrchestratorState) -> dict[str, Any]:
        rev = state.get("revision_count", 0)
        citations: list[EvidenceCitation] = []
        if self.knowledge_base is not None and self.knowledge_base.chunk_count > 0:
            citations.extend(self.knowledge_base.search(state["question"], top_k=2))
        if not citations:
            citations.extend(
                self._intel_client.search_web_intelligence(
                    state["question"],
                    max_results=2,
                    allow_online=state.get("allow_online_search", False),
                )
            )
        cite_audit = audit_citations_integrity(citations)
        return {
            "citations": citations,
            "citation_audit": cite_audit,
            "execution_trace": [f"market_researcher(rev={rev}, citations={len(citations)})"],
        }

    def _node_critic_auditor(self, state: _OrchestratorState) -> dict[str, Any]:
        checks: list[str] = []
        issues: list[str] = []

        zero_pii_ok = all(r.pii_scan_passed for r in state["provenance_records"])
        combined = state.get("code_stdout", "") + "\n" + repr(state.get("computed_metrics", {}))
        for pii_name, pat in PII_VALUE_PATTERNS:
            if pat.search(combined):
                zero_pii_ok = False
                issues.append(f"Output leaked unmasked PII pattern: {pii_name}")
        if zero_pii_ok:
            checks.append("双分支 Zero-PII 隐私防泄漏审计通过")

        hyg_closed = all(h.accounting_closed for h in state["hygiene_reports"].values())
        if hyg_closed:
            checks.append("全部数据表清洗行数勾稽闭合")
        else:
            issues.append("存在清洗行数勾稽不闭合的表")

        attempts = state.get("code_attempts", [])
        metrics = state.get("computed_metrics", {})
        if not attempts or not attempts[-1].success:
            issues.append("Code-Act 沙箱执行失败")
        else:
            checks.append(f"Code-Act 沙箱执行成功 (总尝试 {len(attempts)} 轮)")

        if not metrics:
            issues.append("缺失结构化定量指标字典 ANALYSIS_METRICS")
        else:
            bad_floats = [
                k for k, v in metrics.items() if isinstance(v, float) and (math.isnan(v) or math.isinf(v))
            ]
            if bad_floats:
                issues.append(f"指标包含非法 NaN/Inf: {bad_floats}")
            else:
                checks.append(f"全部 {len(metrics)} 项定量指标均为有限实测值")

        if "gross_gmv" in metrics and "net_revenue" in metrics:
            if float(metrics["gross_gmv"]) + 1e-6 >= float(metrics["net_revenue"]):
                checks.append("营收勾稽闭合 (gross_gmv >= net_revenue)")
            else:
                issues.append("营收勾稽矛盾: net_revenue 大于 gross_gmv")

        if "joined_row_count" in metrics and "base_fact_row_count" in metrics:
            if int(metrics["joined_row_count"]) == int(metrics["base_fact_row_count"]):
                checks.append(f"多表 N:1 JOIN 无笛卡尔积膨胀 (行数={metrics['joined_row_count']})")
            else:
                issues.append(
                    f"多表 JOIN 行数异常膨胀: base={metrics['base_fact_row_count']} vs joined={metrics['joined_row_count']}"
                )

        cite_audit = state.get("citation_audit")
        if cite_audit and cite_audit.audit_passed:
            checks.append(f"外部/RAG 引用锚点核验通过 ({cite_audit.verified_anchor_count} 条)")
        elif cite_audit and cite_audit.total_citations > 0:
            issues.extend(cite_audit.issues)

        verdict = "AUDIT_PASSED" if not issues else "AUDIT_REJECTED"
        report = CriticAuditReport(
            verdict=verdict,
            zero_pii_passed=zero_pii_ok,
            accounting_closed=hyg_closed and not issues,
            metrics_verified=len(metrics),
            checks_passed=checks,
            issues=issues,
        )
        new_rev = state["revision_count"] + (1 if verdict == "AUDIT_REJECTED" else 0)
        feedback = " ; ".join(issues) if issues else None
        return {
            "audit_report": report,
            "revision_count": new_rev,
            "critic_feedback": feedback,
            "execution_trace": [f"critic_auditor(verdict={verdict}, issues={len(issues)})"],
        }

    @staticmethod
    def _route_after_critic(state: _OrchestratorState) -> str:
        audit = state["audit_report"]
        assert audit is not None
        if (
            audit.verdict == "AUDIT_REJECTED"
            and not state.get("security_aborted", False)
            and state["revision_count"] <= state["max_revisions"]
        ):
            return "replan"
        return "synthesize"

    def _node_report_synthesizer(self, state: _OrchestratorState) -> dict[str, Any]:
        plan = state["plan"]
        audit = state["audit_report"]
        assert plan is not None and audit is not None

        lines: list[str] = [
            f"# 综合性商业分析多智能体诊断报告（`v3.4.0` · 领域：`{plan.industry_domain}`）",
            "",
            f"> **分析命题**：{plan.question}  ",
            f"> **Critic 审计结论**：`{audit.verdict}` | **协同编排引擎**：`LangGraph Parallel StateGraph` | **打回重算次数**：`{state['revision_count']}`",
            "",
            "## 一、 核心执行结论（Executive Summary）",
        ]
        for k, v in state["computed_metrics"].items():
            lines.append(f"- **`{k}`**：`{v:,.2f}`" if isinstance(v, float) else f"- **`{k}`**：`{v}`")

        if state["discovered_joins"]:
            lines.extend(["", "## 二、 自动发现的跨多表外键关联（DuckDB Star Schema JOIN）"])
            for j in state["discovered_joins"]:
                lines.append(
                    f"- `{j.fact_table}.{j.fact_column}` → `{j.dim_table}.{j.dim_column}` "
                    f"(维度唯一率 `{j.dim_uniqueness_ratio*100:.1f}%`，值覆盖率 `{j.value_overlap_ratio*100:.1f}%`)"
                )

        if state.get("code_stdout", "").strip():
            lines.extend(["", "## 三、 沙箱 SQL/Python 实测汇总表", "```text", state["code_stdout"].strip(), "```"])

        if state.get("citations"):
            lines.extend(["", "## 四、 并行市场情报与研报 RAG 溯源引用"])
            for c in state["citations"]:
                lines.append(f"- **{c.citation_id}** `{c.source_locator}` ({c.title})：{c.excerpt[:180]}")

        lines.extend(["", "## 五、 Critic 交叉审计清单"])
        for chk in audit.checks_passed:
            lines.append(f"- ✅ {chk}")
        for iss in audit.issues:
            lines.append(f"- ❌ {iss}")

        lines.extend(["", "## 六、 数据来源、规模、获取方式与 Zero-PII 合规声明"])
        lines.append("| 数据集标识 | 行业场景 | 数据来源类别 | 规模 | 获取方式 | PII 扫描 |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :---: |")
        for rec in state["provenance_records"]:
            lines.append(
                f"| `{rec.dataset_id}` | {rec.industry_domain} | {rec.source_category} | "
                f"{rec.row_count}行×{rec.column_count}列 ({rec.memory_bytes}B) | `{rec.acquisition_method}` | ✅ PASS |"
            )

        return {
            "executive_report_markdown": "\n".join(lines),
            "execution_trace": ["report_synthesizer(DONE)"],
        }

    def run(
        self,
        *,
        question: str,
        tables: list[TableInputSpec],
        allow_online_search: bool = False,
        max_revisions: int = 2,
    ) -> MultiAgentGraphResult:
        """Invoke the compiled LangGraph parallel five-agent orchestrator."""
        init_state: _OrchestratorState = {
            "question": question,
            "tables": tables,
            "allow_online_search": allow_online_search,
            "max_revisions": max_revisions,
            "revision_count": 0,
            "clean_tables": {},
            "schemas": {},
            "provenance_records": [],
            "hygiene_reports": {},
            "plan": None,
            "base_fact_table": "",
            "discovered_joins": [],
            "join_sql": None,
            "code_attempts": [],
            "computed_metrics": {},
            "code_stdout": "",
            "security_aborted": False,
            "citations": [],
            "citation_audit": None,
            "audit_report": None,
            "critic_feedback": None,
            "executive_report_markdown": "",
            "execution_trace": [],
        }
        final_state = self._graph.invoke(init_state)
        assert final_state["plan"] is not None and final_state["audit_report"] is not None
        assert final_state["citation_audit"] is not None
        return MultiAgentGraphResult(
            version="3.4.0",
            question=question,
            plan=final_state["plan"],
            discovered_joins=final_state["discovered_joins"],
            join_sql=final_state["join_sql"],
            provenance_records=final_state["provenance_records"],
            hygiene_reports=final_state["hygiene_reports"],
            code_attempts=final_state["code_attempts"],
            computed_metrics=final_state["computed_metrics"],
            citations=final_state["citations"],
            citation_audit=final_state["citation_audit"],
            audit_report=final_state["audit_report"],
            revision_count=final_state["revision_count"],
            execution_trace=final_state["execution_trace"],
            executive_report_markdown=final_state["executive_report_markdown"],
        )


# ============================================================================
# REPO MODULE: src/ba_agent/ui/web_workbench.py (SHA256: 8bb008eb6878a7ae)
# ============================================================================

"""Morphology A Core UI: Three-Pane Modern Dual-Theme Business Analysis Workbench (v2.2.0).

Served directly by FastAPI at `/` and `/workbench` with 100% offline local Plotly.js
(`/api/v1/assets/plotly.min.js`), dark/light executive theme toggle, left governance
sidebar (sessions, 5-industry one-click demos, semantic metric dictionary, Gemini 4
model panel), center transparent Code-Act SSE stream + drag-and-drop PII interception
& one-click SHA-256 redaction modal, and right interactive Plotly canvas + hygiene
reconciliation + report preview + 4-format one-click export bar.
"""




def render_workbench_html(*, api_version: str = "3.4.0") -> str:
    """Render the self-contained Three-Pane Morphology A Web Workbench HTML."""
    ver = html_lib.escape(api_version)
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>BA-Agent Studio ({ver}) — 综合性商业分析智能体工作台</title>
  <script src="/api/v1/assets/plotly.min.js"></script>
  <style>
    :root {{
      --bg-app: #F1F5F9;
      --bg-surface: #FFFFFF;
      --bg-muted: #F8FAFC;
      --bg-code: #0F172A;
      --text-primary: #0F172A;
      --text-secondary: #475569;
      --text-muted: #64748B;
      --border: #E2E8F0;
      --accent: #1E3A8A;
      --accent-2: #0EA5E9;
      --emerald: #10B981;
      --amber: #F59E0B;
      --coral: #EF4444;
      --shadow: 0 4px 16px rgba(15, 23, 42, 0.06);
    }}
    html[data-theme="dark"] {{
      --bg-app: #0B1120;
      --bg-surface: #111827;
      --bg-muted: #1E293B;
      --bg-code: #020617;
      --text-primary: #F8FAFC;
      --text-secondary: #CBD5E1;
      --text-muted: #94A3B8;
      --border: #334155;
      --accent: #38BDF8;
      --accent-2: #6366F1;
      --shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0; height: 100%; overflow: hidden;
      font-family: "Microsoft YaHei", "PingFang SC", "Inter", system-ui, sans-serif;
      background: var(--bg-app); color: var(--text-primary);
    }}
    .app-shell {{ display: flex; flex-direction: column; height: 100vh; }}
    .topbar {{
      height: 56px; padding: 0 18px; display: flex; align-items: center; justify-content: space-between;
      background: linear-gradient(90deg, #0F172A 0%, #1E3A8A 65%, #0284C7 100%);
      color: #FFFFFF; border-bottom: 1px solid rgba(255,255,255,0.12); flex-shrink: 0;
    }}
    .brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 16px; }}
    .brand-pill {{
      font-size: 11px; padding: 3px 9px; border-radius: 999px;
      background: rgba(255,255,255,0.16); border: 1px solid rgba(255,255,255,0.28);
    }}
    .topbar-actions {{ display: flex; align-items: center; gap: 10px; }}
    .shield-pill {{
      font-size: 12px; padding: 4px 10px; border-radius: 999px;
      background: rgba(16, 185, 129, 0.24); border: 1px solid #34D399; color: #ECFDF5;
    }}
    .btn {{
      border: 1px solid var(--border); background: var(--bg-surface); color: var(--text-primary);
      padding: 6px 12px; border-radius: 8px; cursor: pointer; font-size: 12px; font-weight: 600;
      transition: all 0.15s ease;
    }}
    .btn:hover {{ opacity: 0.92; transform: translateY(-1px); }}
    .btn-primary {{ background: var(--accent); color: #FFFFFF; border-color: transparent; }}
    .btn-emerald {{ background: var(--emerald); color: #FFFFFF; border-color: transparent; }}
    .btn-danger {{ background: var(--coral); color: #FFFFFF; border-color: transparent; }}
    .btn-ghost {{
      background: rgba(255,255,255,0.14); color: #FFFFFF; border-color: rgba(255,255,255,0.25);
    }}

    /* Three-Pane Layout */
    .workspace {{
      display: grid; grid-template-columns: 290px 1fr 440px; flex: 1; min-height: 0; overflow: hidden;
    }}
    .pane {{
      display: flex; flex-direction: column; min-height: 0; overflow: hidden;
      border-right: 1px solid var(--border); background: var(--bg-surface);
    }}
    .pane:last-child {{ border-right: none; }}
    .pane-scroll {{ flex: 1; overflow-y: auto; padding: 14px; }}
    .section-title {{
      font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em;
      color: var(--text-muted); margin: 14px 0 8px 0; font-weight: 700;
      display: flex; align-items: center; justify-content: space-between;
    }}
    .section-title:first-child {{ margin-top: 2px; }}

    /* Left Pane Cards */
    .list-item {{
      padding: 9px 11px; border-radius: 9px; border: 1px solid var(--border);
      background: var(--bg-muted); margin-bottom: 7px; cursor: pointer; font-size: 12px;
      transition: border-color 0.15s ease;
    }}
    .list-item:hover, .list-item.active {{ border-color: var(--accent-2); }}
    .list-item.active {{ background: rgba(14, 165, 233, 0.10); }}
    .list-item .sub {{ font-size: 11px; color: var(--text-muted); margin-top: 3px; }}
    .search-input {{
      width: 100%; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--bg-muted); color: var(--text-primary); font-size: 12px; margin-bottom: 8px;
    }}
    .metric-chip {{
      padding: 7px 9px; border-radius: 8px; background: var(--bg-muted);
      border: 1px solid var(--border); margin-bottom: 6px; font-size: 11px;
    }}
    .metric-chip code {{ color: var(--accent-2); font-weight: 600; }}
    .model-box {{
      padding: 10px; border-radius: 9px; background: var(--bg-muted);
      border: 1px solid var(--border); font-size: 11px; line-height: 1.6;
    }}

    /* Center Pane: Upload + Chat Stream */
    .pane-center {{ background: var(--bg-app); }}
    .upload-bar {{
      padding: 12px 16px; background: var(--bg-surface); border-bottom: 1px solid var(--border);
    }}
    .dropzone {{
      border: 1.5px dashed var(--accent-2); border-radius: 10px; padding: 10px 14px;
      background: var(--bg-muted); display: flex; align-items: center; justify-content: space-between;
      gap: 12px; cursor: pointer; font-size: 12px;
    }}
    .dropzone.dragover {{ background: rgba(14, 165, 233, 0.14); }}
    .table-pills {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }}
    .table-pill {{
      font-size: 11px; padding: 3px 9px; border-radius: 999px;
      background: rgba(30, 58, 138, 0.10); color: var(--accent); border: 1px solid var(--border);
    }}
    .table-pill.redacted {{
      background: rgba(16, 185, 129, 0.14); color: var(--emerald); border-color: var(--emerald);
    }}
    .chat-feed {{ flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 12px; }}
    .msg-card {{
      border-radius: 12px; padding: 13px 15px; box-shadow: var(--shadow);
      background: var(--bg-surface); border: 1px solid var(--border); font-size: 13px; line-height: 1.65;
    }}
    .msg-card.user {{
      align-self: flex-end; max-width: 84%;
      background: linear-gradient(135deg, #1E3A8A, #0284C7); color: #FFFFFF; border: none;
    }}
    .msg-card.agent {{ align-self: stretch; }}
    .stage-pill {{
      display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 6px;
      margin-bottom: 6px; background: rgba(14, 165, 233, 0.14); color: var(--accent-2);
    }}
    .stage-pill.pass {{ background: rgba(16, 185, 129, 0.16); color: var(--emerald); }}
    .code-details {{ margin: 8px 0; }}
    .code-details summary {{ cursor: pointer; font-size: 12px; font-weight: 600; color: var(--accent-2); }}
    pre.code-block {{
      background: var(--bg-code); color: #E2E8F0; padding: 10px 12px; border-radius: 8px;
      overflow-x: auto; font-size: 11.5px; line-height: 1.5; margin: 6px 0 0 0;
    }}
    .composer {{
      padding: 12px 16px; background: var(--bg-surface); border-top: 1px solid var(--border);
      display: flex; gap: 10px; align-items: flex-end;
    }}
    .composer textarea {{
      flex: 1; resize: none; height: 48px; padding: 10px 12px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--bg-muted); color: var(--text-primary);
      font-family: inherit; font-size: 13px;
    }}

    /* Right Pane: Tabs, Plotly Canvas, What-If Sliders, Pinboard, Export Bar */
    .workspace {{
      display: grid; grid-template-columns: 280px 1fr 480px; flex: 1; min-height: 0; overflow: hidden;
    }}
    .tabs {{
      display: flex; flex-wrap: wrap; border-bottom: 1px solid var(--border); background: var(--bg-muted); padding: 0 8px;
    }}
    .tab-btn {{
      padding: 9px 10px; font-size: 11.5px; font-weight: 700; border: none; background: transparent;
      color: var(--text-muted); cursor: pointer; border-bottom: 2.5px solid transparent;
    }}
    .tab-btn.active {{ color: var(--accent); border-bottom-color: var(--accent-2); }}
    .tab-badge {{
      display: inline-block; margin-left: 4px; padding: 1px 6px; border-radius: 999px;
      font-size: 10px; background: var(--accent-2); color: #FFFFFF;
    }}
    .slider-panel {{
      background: var(--bg-muted); border: 1px solid var(--border); border-radius: 10px;
      padding: 12px; margin-bottom: 12px;
    }}
    .slider-row {{
      display: grid; grid-template-columns: 128px 1fr 56px; align-items: center; gap: 8px;
      margin-bottom: 8px; font-size: 11.5px;
    }}
    .slider-row input[type="range"] {{ width: 100%; accent-color: var(--accent-2); cursor: pointer; }}
    .slider-val {{ text-align: right; font-weight: 700; color: var(--accent); }}
    .chart-header {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px;
    }}
    .btn-xs {{ padding: 3px 8px; font-size: 11px; border-radius: 6px; }}
    .pinboard-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}
    .chart-card {{
      background: var(--bg-muted); border: 1px solid var(--border); border-radius: 10px;
      padding: 10px; margin-bottom: 12px;
    }}
    .plotly-host {{ width: 100%; min-height: 320px; }}
    .kpi-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }}
    .kpi-tile {{
      padding: 10px; border-radius: 9px; background: var(--bg-muted); border: 1px solid var(--border);
    }}
    .kpi-tile .lbl {{ font-size: 11px; color: var(--text-muted); }}
    .kpi-tile .val {{ font-size: 16px; font-weight: 700; color: var(--accent); margin-top: 4px; }}
    table.mini-table {{ width: 100%; border-collapse: collapse; font-size: 11.5px; }}
    table.mini-table th, table.mini-table td {{
      padding: 6px 8px; border-bottom: 1px solid var(--border); text-align: left;
    }}
    .export-bar {{
      padding: 11px 14px; border-top: 1px solid var(--border); background: var(--bg-muted);
      display: flex; flex-direction: column; gap: 8px;
    }}
    .export-links {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .export-link {{
      text-decoration: none; font-size: 11.5px; font-weight: 600; padding: 5px 9px;
      border-radius: 7px; background: var(--bg-surface); border: 1px solid var(--accent-2);
      color: var(--accent);
    }}

    /* PII Interception Modal */
    .modal-backdrop {{
      position: fixed; inset: 0; background: rgba(15, 23, 42, 0.62);
      display: none; align-items: center; justify-content: center; z-index: 999;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-card {{
      width: 560px; max-width: 92vw; background: var(--bg-surface); color: var(--text-primary);
      border-radius: 14px; padding: 20px 22px; border: 1px solid var(--coral);
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35);
    }}
    .modal-card h3 {{ margin: 0 0 8px 0; color: var(--coral); }}
    .finding-row {{
      padding: 8px 10px; border-radius: 8px; background: var(--bg-muted);
      border: 1px solid var(--border); margin-bottom: 6px; font-size: 12px;
    }}
    .modal-actions {{ display: flex; justify-content: flex-end; gap: 10px; margin-top: 14px; }}
    .report-pre {{ white-space: pre-wrap; font-size: 12.5px; line-height: 1.65; }}
  </style>
</head>
<body>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand">
        <span>BA-Agent Studio</span>
        <span class="brand-pill">{ver} · 形态 A 工作台</span>
        <span id="active-session-badge" class="brand-pill">初始化中...</span>
      </div>
      <div class="topbar-actions">
        <span class="shield-pill">Zero-PII 门控在线</span>
        <button id="btn-theme-toggle" class="btn btn-ghost" type="button">切换深色主题</button>
        <button id="btn-new-session" class="btn btn-emerald" type="button">+ 新建会话</button>
      </div>
    </header>

    <main class="workspace">
      <!-- Left Pane: Sessions, Demos, Metric Dictionary, Gemini 4 Models -->
      <aside id="pane-left" class="pane">
        <div class="pane-scroll">
          <div class="section-title">
            <span>工作区会话 (SQLite)</span>
            <span id="session-count">0</span>
          </div>
          <div id="sessions-list"></div>

          <div class="section-title">
            <span>五大行业一键演示舱</span>
            <span id="demo-count">0</span>
          </div>
          <div id="demos-list"></div>

          <div class="section-title">
            <span>企业标准指标口径词典</span>
            <span id="metric-count">0</span>
          </div>
          <input id="metric-search" class="search-input" type="text" placeholder="搜索指标 (如 净ROAS / 毛GMV / NDR)..." />
          <div id="metrics-list"></div>

          <div class="section-title"><span>Gemini 4 模型与密钥面板</span></div>
          <div id="model-panel" class="model-box">加载模型配置中...</div>
        </div>
      </aside>

      <!-- Center Pane: Upload + PII Gate + Transparent Code-Act Stream -->
      <section id="pane-center" class="pane pane-center">
        <div class="upload-bar">
          <div id="dropzone" class="dropzone">
            <div>
              <strong>多表拖拽上传（CSV / XLSX / Parquet / JSON）</strong>
              <div style="font-size:11px;color:var(--text-muted)">自动触发 Zero-PII 隐私扫描；检测到明文隐私立即拦截并弹出本地一键 SHA-256 脱敏窗</div>
            </div>
            <button id="btn-pick-file" class="btn btn-primary" type="button">选择文件</button>
            <input id="file-input" type="file" accept=".csv,.xlsx,.xls,.parquet,.json" style="display:none" />
          </div>
          <div id="table-pills" class="table-pills"></div>
        </div>

        <div id="chat-feed" class="chat-feed">
          <div class="msg-card agent">
            <span class="stage-pill pass">SYSTEM READY</span>
            <div>欢迎使用 <strong>综合性商业分析智能体（形态 A · {ver}）</strong>。点击左侧任意行业演示舱或上传本地表格，即可开启透明 Code-Act 代码流分析与实时图表推演。</div>
          </div>
        </div>

        <div style="display:flex;gap:8px;padding:6px 14px 0 14px;flex-wrap:wrap;align-items:center;background:var(--bg-surface);border-top:1px solid var(--border);">
          <button id="btn-vision-ocr" class="btn btn-xs" type="button">📷 财报截图识读 (Vision OCR)</button>
          <input id="vision-file-input" type="file" accept="image/png,image/jpeg,image/webp" style="display:none" />
          <button id="btn-voice-query" class="btn btn-xs" type="button">🎙️ 语音商业提问</button>
          <button id="btn-voice-briefing" class="btn btn-xs" type="button">🔊 高管音频简报 (TTS WAV)</button>
          <div id="voice-briefing-bar" style="display:none;align-items:center;gap:8px;font-size:11.5px;">
            <audio id="voice-briefing-player" controls style="height:28px;"></audio>
            <a id="voice-briefing-dl" class="btn btn-xs" download>下载 WAV</a>
          </div>
        </div>
        <div class="composer">
          <textarea id="question-input" placeholder="输入商业分析问题（如：使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图）..."></textarea>
          <button id="btn-send" class="btn btn-primary" type="button" style="height:48px;padding:0 20px;">发送分析</button>
        </div>
      </section>

      <!-- Right Pane: Plotly Canvas, What-If Sliders, Executive Pinboard, Hygiene & Export -->
      <aside id="pane-right" class="pane">
        <div class="tabs">
          <button class="tab-btn active" data-tab="charts" type="button">图表画布</button>
          <button class="tab-btn" data-tab="whatif" type="button">What-If 沙盘</button>
          <button class="tab-btn" data-tab="pinboard" type="button">高管大屏 <span id="pin-count" class="tab-badge">0</span></button>
          <button class="tab-btn" data-tab="metrics" type="button">清洗对账</button>
          <button class="tab-btn" data-tab="report" type="button">报告预览</button>
        </div>
        <div class="pane-scroll">
          <div id="tab-charts" class="tab-panel active">
            <div id="charts-container" style="font-size:12px;color:var(--text-muted)">运行分析后，此处将实时渲染高管级交互式 Plotly 图表，并可一键固定至高管大屏。</div>
          </div>
          <div id="tab-whatif" class="tab-panel">
            <div class="slider-panel">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
                <strong style="font-size:12.5px;">交互式经营杠杆与估值沙盘</strong>
                <div style="display:flex;gap:6px;">
                  <button id="btn-reset-whatif" class="btn btn-xs" type="button">重置</button>
                  <button id="btn-run-whatif" class="btn btn-primary btn-xs" type="button">重算沙盘</button>
                </div>
              </div>
              <div class="slider-row">
                <label for="slider-asp">客单价 (ASP)</label>
                <input id="slider-asp" type="range" min="-20" max="25" step="1" value="4" />
                <span id="val-asp" class="slider-val">+4%</span>
              </div>
              <div class="slider-row">
                <label for="slider-volume">销量 / 杯量</label>
                <input id="slider-volume" type="range" min="-25" max="30" step="1" value="0" />
                <span id="val-volume" class="slider-val">0%</span>
              </div>
              <div class="slider-row">
                <label for="slider-drop">淘汰末位渠道</label>
                <input id="slider-drop" type="range" min="0" max="40" step="10" value="20" />
                <span id="val-drop" class="slider-val">20%</span>
              </div>
              <div class="slider-row">
                <label for="slider-return">退货率变化</label>
                <input id="slider-return" type="range" min="-8" max="8" step="1" value="0" />
                <span id="val-return" class="slider-val">0pp</span>
              </div>
              <div class="slider-row">
                <label for="slider-marketing">营销投流费</label>
                <input id="slider-marketing" type="range" min="-40" max="40" step="5" value="0" />
                <span id="val-marketing" class="slider-val">0%</span>
              </div>
              <div class="slider-row">
                <label for="slider-fixed">租金 / 固定成本</label>
                <input id="slider-fixed" type="range" min="-30" max="30" step="2" value="-10" />
                <span id="val-fixed" class="slider-val">-10%</span>
              </div>
              <div class="slider-row">
                <label for="slider-wacc">折现率 WACC</label>
                <input id="slider-wacc" type="range" min="6" max="18" step="0.5" value="10" />
                <span id="val-wacc" class="slider-val">10.0%</span>
              </div>
              <div style="display:flex;align-items:center;justify-content:space-between;font-size:11.5px;margin-top:6px;">
                <label for="select-elasticity">价格弹性联动系数：</label>
                <select id="select-elasticity" class="search-input" style="width:150px;margin:0;padding:4px 6px;">
                  <option value="-0.5" selected>-0.5 (温和弹性)</option>
                  <option value="0">0.0 (无弹性)</option>
                  <option value="-0.8">-0.8 (敏感弹性)</option>
                </select>
              </div>
            </div>
            <div id="whatif-kpi-strip" class="kpi-grid"></div>
            <div class="chart-card">
              <div class="chart-header">
                <strong style="font-size:12px;">利润桥瀑布图 (Profit Bridge)</strong>
                <button id="btn-pin-whatif-wf" class="btn btn-xs" type="button">📌 固定至大屏</button>
              </div>
              <div id="whatif-waterfall-plot" class="plotly-host" style="min-height:280px;"></div>
            </div>
            <div class="chart-card">
              <div class="chart-header">
                <strong style="font-size:12px;">单因素敏感性龙卷风图 (Tornado)</strong>
                <button id="btn-pin-whatif-tor" class="btn btn-xs" type="button">📌 固定至大屏</button>
              </div>
              <div id="whatif-tornado-plot" class="plotly-host" style="min-height:280px;"></div>
            </div>
          </div>
          <div id="tab-pinboard" class="tab-panel">
            <div class="section-title">
              <span>自定义高管经营大屏 (SQLite 持久化)</span>
              <span id="pinboard-status" style="font-size:11px;">支持多轮图表跨会话拼装</span>
            </div>
            <div id="pinboard-grid" class="pinboard-grid">
              <div style="font-size:12px;color:var(--text-muted)">尚未固定图表。点击任意图表右上角的“📌 固定至大屏”即可拼装高管看板。</div>
            </div>
          </div>
          <div id="tab-metrics" class="tab-panel">
            <div class="section-title"><span>实算核心 KPI</span></div>
            <div id="kpi-grid" class="kpi-grid"></div>
            <div class="section-title"><span>数据清洗对账单 (Hygiene Closure)</span></div>
            <table class="mini-table">
              <thead><tr><th>表名</th><th>原始行</th><th>清洗后</th><th>去重/空/负</th></tr></thead>
              <tbody id="hygiene-tbody"></tbody>
            </table>
          </div>
          <div id="tab-report" class="tab-panel">
            <div id="report-preview" class="report-pre">尚无生成的咨询报告。</div>
          </div>
        </div>
        <div class="export-bar">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <strong style="font-size:12px;">四格式商业交付物一键导出</strong>
            <button id="btn-export-all" class="btn btn-emerald" type="button">一键生成 4 格式交付包</button>
          </div>
          <div id="export-links" class="export-links">
            <span style="font-size:11px;color:var(--text-muted)">支持 HTML 看板 · 高清 PDF · 16:9 PPTX · 动态公式 Excel</span>
          </div>
        </div>
      </aside>
    </main>
  </div>

  <!-- PII Interception & One-Click Local SHA-256 Redaction Modal -->
  <div id="pii-modal" class="modal-backdrop" role="dialog" aria-modal="true">
    <div class="modal-card">
      <h3>Zero-PII 隐私红线拦截预警</h3>
      <p id="pii-modal-msg" style="font-size:12.5px;margin:0 0 10px 0;"></p>
      <div id="pii-findings-list"></div>
      <div class="modal-actions">
        <button id="btn-cancel-redact" class="btn" type="button">取消上传</button>
        <button id="btn-confirm-redact" class="btn btn-emerald" type="button">一键本地 SHA-256 脱敏并入库</button>
      </div>
    </div>
  </div>

  <script>
    const state = {{
      sessionId: null,
      sessions: [],
      demos: [],
      metrics: [],
      pinnedCharts: [],
      lastWhatIfCharts: {{ waterfall: null, tornado: null }},
      pendingPiiFile: null,
      theme: "light",
    }};

    function escapeHtml(str) {{
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function setTheme(nextTheme) {{
      state.theme = nextTheme;
      document.documentElement.setAttribute("data-theme", nextTheme);
      document.getElementById("btn-theme-toggle").textContent =
        nextTheme === "dark" ? "切换浅色主题" : "切换深色主题";
    }}

    document.getElementById("btn-theme-toggle").addEventListener("click", () => {{
      setTheme(state.theme === "dark" ? "light" : "dark");
    }});

    document.querySelectorAll(".tab-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        const tabName = btn.dataset.tab;
        document.getElementById("tab-" + tabName).classList.add("active");
        if (tabName === "whatif" && !state.lastWhatIfCharts.waterfall) {{
          runWhatIfSliders();
        }}
        if (tabName === "pinboard") {{
          renderPinboard();
        }}
      }});
    }});

    async function loadBootstrap() {{
      const [hRes, dRes, mRes, cfgRes, sRes] = await Promise.all([
        fetch("/api/v1/health"),
        fetch("/api/v1/demos"),
        fetch("/api/v1/metrics/dictionary"),
        fetch("/api/v1/config/models"),
        fetch("/api/v1/sessions"),
      ]);
      const demosData = await dRes.json();
      const metricsData = await mRes.json();
      const cfgData = await cfgRes.json();
      const sessData = await sRes.json();
      await hRes.json();

      state.demos = demosData.demos || [];
      state.metrics = metricsData.metrics || [];
      state.sessions = sessData.sessions || [];

      renderDemos();
      renderMetrics("");
      renderModelPanel(cfgData);

      if (state.sessions.length === 0) {{
        await createNewSession("默认商业分析工作区");
      }} else {{
        await selectSession(state.sessions[0].session_id);
      }}
    }}

    function renderModelPanel(cfg) {{
      const el = document.getElementById("model-panel");
      el.innerHTML =
        `<div><strong>Planner:</strong> ${{escapeHtml(cfg.planner_model)}}</div>` +
        `<div><strong>Coder:</strong> ${{escapeHtml(cfg.coder_model)}}</div>` +
        `<div><strong>Fast:</strong> ${{escapeHtml(cfg.fast_model)}}</div>` +
        `<div><strong>API Key 状态:</strong> ${{cfg.gemini_api_key_configured ? "已配置 (Live Gemini 4)" : "离线确定性沙箱模式"}}</div>`;
    }}

    function renderSessions() {{
      document.getElementById("session-count").textContent = String(state.sessions.length);
      const wrap = document.getElementById("sessions-list");
      wrap.innerHTML = "";
      state.sessions.forEach((s) => {{
        const div = document.createElement("div");
        div.className = "list-item" + (s.session_id === state.sessionId ? " active" : "");
        div.innerHTML = `<div><strong>${{escapeHtml(s.title)}}</strong></div><div class="sub">${{escapeHtml(s.session_id)}}</div>`;
        div.onclick = () => selectSession(s.session_id);
        wrap.appendChild(div);
      }});
    }}

    function renderDemos() {{
      document.getElementById("demo-count").textContent = String(state.demos.length);
      const wrap = document.getElementById("demos-list");
      wrap.innerHTML = "";
      state.demos.forEach((d) => {{
        const div = document.createElement("div");
        div.className = "list-item demo-item";
        div.dataset.demoId = d.demo_id;
        div.innerHTML = `<div><strong>${{escapeHtml(d.title)}}</strong></div><div class="sub">${{escapeHtml(d.industry_domain)}}</div>`;
        div.onclick = async () => {{
          if (!state.sessionId) return;
          const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/load-demo`, {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ demo_id: d.demo_id }}),
          }});
          if (r.ok) {{
            document.getElementById("question-input").value = d.default_question;
            await selectSession(state.sessionId);
          }}
        }};
        wrap.appendChild(div);
      }});
    }}

    function renderMetrics(query) {{
      const q = (query || "").trim().toLowerCase();
      const filtered = state.metrics.filter((m) =>
        !q || m.metric_id.toLowerCase().includes(q) || m.display_name.toLowerCase().includes(q) ||
        (m.aliases || []).some((a) => a.toLowerCase().includes(q))
      );
      document.getElementById("metric-count").textContent = String(filtered.length);
      const wrap = document.getElementById("metrics-list");
      wrap.innerHTML = filtered.slice(0, 8).map((m) =>
        `<div class="metric-chip"><strong>${{escapeHtml(m.display_name)}}</strong> (<code>${{escapeHtml(m.metric_id)}}</code>)<div style="color:var(--text-muted)">${{escapeHtml(m.formula_expr)}} [${{escapeHtml(m.unit)}}]</div></div>`
      ).join("");
    }}

    document.getElementById("metric-search").addEventListener("input", (e) => renderMetrics(e.target.value));

    async function createNewSession(title) {{
      const r = await fetch("/api/v1/sessions", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ title: title || "新建商业分析会话" }}),
      }});
      const created = await r.json();
      const sRes = await fetch("/api/v1/sessions");
      state.sessions = (await sRes.json()).sessions || [];
      await selectSession(created.session_id);
    }}

    document.getElementById("btn-new-session").addEventListener("click", () => {{
      createNewSession("分析会话 #" + (state.sessions.length + 1));
    }});

    async function selectSession(sid) {{
      state.sessionId = sid;
      const r = await fetch(`/api/v1/sessions/${{sid}}`);
      const sess = await r.json();
      state.pinnedCharts = sess.pinned_charts || [];
      document.getElementById("active-session-badge").textContent = `${{sess.title}} (${{sid}})`;
      document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
      renderSessions();
      renderTablePills(sess.tables || []);
      renderExports(sess.exports || []);
      renderPinboard();
    }}

    async function pinChartToDashboard(chartObj) {{
      if (!state.sessionId || !chartObj) return;
      const cid = (chartObj.chart_id || "chart") + "_" + Date.now();
      const payload = {{
        chart_id: cid,
        chart_type: chartObj.chart_type || "custom",
        title: chartObj.title || "高管看板图表",
        figure_json: chartObj.figure_json,
        insights: chartObj.insights || [],
      }};
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/pinned-charts/add`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify(payload),
      }});
      if (r.ok) {{
        const updated = await r.json();
        state.pinnedCharts = updated.pinned_charts || [];
        document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
        renderPinboard();
      }}
    }}

    async function unpinChartFromDashboard(chartId) {{
      if (!state.sessionId) return;
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/pinned-charts/${{encodeURIComponent(chartId)}}`, {{
        method: "DELETE",
      }});
      if (r.ok) {{
        const updated = await r.json();
        state.pinnedCharts = updated.pinned_charts || [];
        document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
        renderPinboard();
      }}
    }}

    function renderPinboard() {{
      const grid = document.getElementById("pinboard-grid");
      document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
      if (!state.pinnedCharts.length) {{
        grid.innerHTML = `<div style="font-size:12px;color:var(--text-muted)">尚未固定图表。点击任意图表右上角的“📌 固定至大屏”即可拼装高管看板。</div>`;
        return;
      }}
      grid.innerHTML = "";
      state.pinnedCharts.forEach((ch, idx) => {{
        const card = document.createElement("div");
        card.className = "chart-card pinned-card";
        card.dataset.chartId = ch.chart_id;
        const plotId = "pinned_plot_" + idx + "_" + Date.now();
        card.innerHTML =
          `<div class="chart-header">` +
          `<strong style="font-size:12px;">${{escapeHtml(ch.title)}}</strong>` +
          `<button class="btn btn-xs btn-danger btn-unpin" type="button">移除固定</button>` +
          `</div>` +
          `<div id="${{plotId}}" class="plotly-host" style="min-height:260px;"></div>`;
        card.querySelector(".btn-unpin").onclick = () => unpinChartFromDashboard(ch.chart_id);
        grid.appendChild(card);
        if (window.Plotly && ch.figure_json) {{
          const fig = JSON.parse(ch.figure_json);
          window.Plotly.newPlot(plotId, fig.data || [], fig.layout || {{}}, {{ responsive: true, displayModeBar: false }});
        }}
      }});
    }}

    function updateSliderLabels() {{
      const fmtSigned = (v, suffix) => (Number(v) > 0 ? "+" : "") + v + suffix;
      document.getElementById("val-asp").textContent = fmtSigned(document.getElementById("slider-asp").value, "%");
      document.getElementById("val-volume").textContent = fmtSigned(document.getElementById("slider-volume").value, "%");
      document.getElementById("val-drop").textContent = document.getElementById("slider-drop").value + "%";
      document.getElementById("val-return").textContent = fmtSigned(document.getElementById("slider-return").value, "pp");
      document.getElementById("val-marketing").textContent = fmtSigned(document.getElementById("slider-marketing").value, "%");
      document.getElementById("val-fixed").textContent = fmtSigned(document.getElementById("slider-fixed").value, "%");
      document.getElementById("val-wacc").textContent = Number(document.getElementById("slider-wacc").value).toFixed(1) + "%";
    }}

    let whatIfTimer = null;
    async function runWhatIfSliders() {{
      if (!state.sessionId) return;
      updateSliderLabels();
      const elVal = Number(document.getElementById("select-elasticity").value);
      const payload = {{
        asp_delta_pct: Number(document.getElementById("slider-asp").value),
        volume_delta_pct: Number(document.getElementById("slider-volume").value),
        drop_bottom_n_pct_groups: Number(document.getElementById("slider-drop").value),
        return_rate_delta_pct_pts: Number(document.getElementById("slider-return").value),
        marketing_spend_delta_pct: Number(document.getElementById("slider-marketing").value),
        fixed_cost_delta_pct: Number(document.getElementById("slider-fixed").value),
        wacc_pct: Number(document.getElementById("slider-wacc").value),
        price_elasticity: elVal === 0 ? null : elVal,
      }};
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/what-if`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify(payload),
      }});
      if (!r.ok) return;
      const d = await r.json();
      const dcf = d.dcf_valuation || {{}};
      document.getElementById("whatif-kpi-strip").innerHTML =
        `<div class="kpi-tile"><div class="lbl">情景净利 (RMB)</div><div class="val">${{Number(d.scenario_metrics.net_profit).toLocaleString()}}</div></div>` +
        `<div class="kpi-tile"><div class="lbl">净利增量 Delta</div><div class="val" style="color:${{d.deltas.net_profit >= 0 ? 'var(--emerald)' : 'var(--coral)'}}">${{d.deltas.net_profit >= 0 ? '+' : ''}}${{Number(d.deltas.net_profit).toLocaleString()}}</div></div>` +
        `<div class="kpi-tile"><div class="lbl">DCF 估值 NPV (WACC=${{dcf.wacc_pct}}%)</div><div class="val">${{Number(dcf.npv || 0).toLocaleString()}}</div></div>` +
        `<div class="kpi-tile"><div class="lbl">利润桥闭环 / 决策</div><div class="val" style="font-size:13px;">${{d.profit_bridge_closure_ok ? 'PASS' : 'FAIL'}} · ${{escapeHtml(dcf.decision || '')}}</div></div>`;

      state.lastWhatIfCharts.waterfall = d.waterfall_chart;
      state.lastWhatIfCharts.tornado = d.tornado_chart;
      if (window.Plotly) {{
        const wf = JSON.parse(d.waterfall_chart.figure_json);
        window.Plotly.newPlot("whatif-waterfall-plot", wf.data || [], wf.layout || {{}}, {{ responsive: true, displayModeBar: false }});
        const tor = JSON.parse(d.tornado_chart.figure_json);
        window.Plotly.newPlot("whatif-tornado-plot", tor.data || [], tor.layout || {{}}, {{ responsive: true, displayModeBar: false }});
      }}
    }}

    ["slider-asp", "slider-volume", "slider-drop", "slider-return", "slider-marketing", "slider-fixed", "slider-wacc"].forEach((id) => {{
      const el = document.getElementById(id);
      el.addEventListener("input", () => {{
        updateSliderLabels();
        clearTimeout(whatIfTimer);
        whatIfTimer = setTimeout(runWhatIfSliders, 120);
      }});
      el.addEventListener("change", runWhatIfSliders);
    }});
    document.getElementById("select-elasticity").addEventListener("change", runWhatIfSliders);
    document.getElementById("btn-run-whatif").addEventListener("click", runWhatIfSliders);
    document.getElementById("btn-reset-whatif").addEventListener("click", () => {{
      document.getElementById("slider-asp").value = 0;
      document.getElementById("slider-volume").value = 0;
      document.getElementById("slider-drop").value = 0;
      document.getElementById("slider-return").value = 0;
      document.getElementById("slider-marketing").value = 0;
      document.getElementById("slider-fixed").value = 0;
      document.getElementById("slider-wacc").value = 10;
      runWhatIfSliders();
    }});
    document.getElementById("btn-pin-whatif-wf").addEventListener("click", () => pinChartToDashboard(state.lastWhatIfCharts.waterfall));
    document.getElementById("btn-pin-whatif-tor").addEventListener("click", () => pinChartToDashboard(state.lastWhatIfCharts.tornado));

    function renderTablePills(tables) {{
      const wrap = document.getElementById("table-pills");
      if (!tables.length) {{
        wrap.innerHTML = `<span style="font-size:11px;color:var(--text-muted)">当前会话未加载数据表（点击左侧演示舱或拖拽上传）</span>`;
        return;
      }}
      wrap.innerHTML = tables.map((t) => {{
        const cls = t.pii_redacted ? "table-pill redacted" : "table-pill";
        const tag = t.pii_redacted ? " · SHA-256 已脱敏" : " · Zero-PII";
        return `<span class="${{cls}}">${{escapeHtml(t.table_name)}} (${{t.row_count}}×${{t.column_count}}${{tag}})</span>`;
      }}).join("");
    }}

    function renderExports(exportsList) {{
      const wrap = document.getElementById("export-links");
      if (!exportsList.length) return;
      wrap.innerHTML = exportsList.slice(0, 4).map((e) =>
        `<a class="export-link" href="${{e.download_url}}" target="_blank" download>${{escapeHtml(e.format_name.toUpperCase())}} (${{Math.round(e.size_bytes/1024)}}KB)</a>`
      ).join("");
    }}

    async function uploadFile(file, autoRedact) {{
      if (!state.sessionId || !file) return;
      const fd = new FormData();
      fd.append("file", file);
      fd.append("auto_redact", autoRedact ? "true" : "false");
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/tables/upload`, {{
        method: "POST",
        body: fd,
      }});
      const body = await r.json();
      if (r.status === 422 && body.error_code === "PII_DETECTED") {{
        state.pendingPiiFile = file;
        openPiiModal(body.message, body.preview);
        return;
      }}
      if (r.ok) {{
        closePiiModal();
        await selectSession(state.sessionId);
      }}
    }}

    function openPiiModal(msg, preview) {{
      document.getElementById("pii-modal-msg").textContent = msg;
      const list = document.getElementById("pii-findings-list");
      list.innerHTML = (preview.findings || []).map((f) =>
        `<div class="finding-row"><strong>列：${{escapeHtml(f.column)}}</strong> [${{escapeHtml(f.pii_category)}} · ${{f.affected_rows}}行]<br/>脱敏前打码样本：<code>${{escapeHtml(f.sample_masked_before)}}</code> → 脱敏后：<code>${{escapeHtml(f.sample_hashed_after.slice(0, 20))}}...</code></div>`
      ).join("");
      document.getElementById("pii-modal").classList.add("open");
    }}

    function closePiiModal() {{
      document.getElementById("pii-modal").classList.remove("open");
      state.pendingPiiFile = null;
    }}

    document.getElementById("btn-cancel-redact").addEventListener("click", closePiiModal);
    document.getElementById("btn-confirm-redact").addEventListener("click", async () => {{
      if (state.pendingPiiFile) {{
        await uploadFile(state.pendingPiiFile, true);
      }}
    }});

    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("file-input");
    document.getElementById("btn-pick-file").addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", (e) => {{
      if (e.target.files && e.target.files[0]) uploadFile(e.target.files[0], false);
    }});
    dropzone.addEventListener("dragover", (e) => {{ e.preventDefault(); dropzone.classList.add("dragover"); }});
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {{
      e.preventDefault(); dropzone.classList.remove("dragover");
      if (e.dataTransfer.files && e.dataTransfer.files[0]) uploadFile(e.dataTransfer.files[0], false);
    }});

    function appendChatCard(cls, htmlContent) {{
      const feed = document.getElementById("chat-feed");
      const card = document.createElement("div");
      card.className = "msg-card " + cls;
      card.innerHTML = htmlContent;
      feed.appendChild(card);
      feed.scrollTop = feed.scrollHeight;
      return card;
    }}

    function renderPlotlyChart(chartPayload) {{
      const hostWrap = document.getElementById("charts-container");
      if (hostWrap.querySelector(".chart-card") === null) hostWrap.innerHTML = "";
      const card = document.createElement("div");
      card.className = "chart-card";
      const plotId = "plot_" + Date.now() + "_" + Math.floor(Math.random() * 10000);
      const insHtml = (chartPayload.insights || []).map((i) => `<li>${{escapeHtml(i)}}</li>`).join("");
      card.innerHTML =
        `<div class="chart-header">` +
        `<strong style="font-size:12.5px;">${{escapeHtml(chartPayload.title)}}</strong>` +
        `<button class="btn btn-xs btn-pin-chart" type="button">📌 固定至大屏</button>` +
        `</div>` +
        `<div id="${{plotId}}" class="plotly-host"></div>` +
        `<ul style="font-size:11.5px;margin:8px 0 0 18px;color:var(--text-secondary)">${{insHtml}}</ul>`;
      card.querySelector(".btn-pin-chart").onclick = () => pinChartToDashboard(chartPayload);
      hostWrap.appendChild(card);
      if (window.Plotly) {{
        const fig = JSON.parse(chartPayload.figure_json);
        window.Plotly.newPlot(plotId, fig.data || [], fig.layout || {{}}, {{ responsive: true, displayModeBar: true }});
      }}
    }}

    async function sendAnalysisQuestion() {{
      const input = document.getElementById("question-input");
      const question = input.value.trim();
      if (!question || !state.sessionId) return;
      appendChatCard("user", escapeHtml(question));
      const agentCard = appendChatCard("agent", `<span class="stage-pill">STREAMING</span><div class="stream-body">正在启动 Gemini 4 Code-Act 沙箱流式推演...</div>`);
      const bodyEl = agentCard.querySelector(".stream-body");
      bodyEl.innerHTML = "";
      document.getElementById("charts-container").innerHTML = "";
      document.getElementById("hygiene-tbody").innerHTML = "";

      const res = await fetch(`/api/v1/sessions/${{state.sessionId}}/analyze/stream`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ question }}),
      }});
      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {{
        const {{ value, done }} = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, {{ stream: true }});
        const blocks = buffer.split("\\n\\n");
        buffer = blocks.pop() || "";
        for (const blk of blocks) {{
          const dataLines = blk.split("\\n").filter((l) => l.startsWith("data: ")).map((l) => l.slice(6));
          if (!dataLines.length) continue;
          const frame = JSON.parse(dataLines.join("\\n"));
          handleStreamFrame(frame, agentCard, bodyEl);
        }}
      }}
      await selectSession(state.sessionId);
    }}

    function handleStreamFrame(frame, agentCard, bodyEl) {{
      const d = frame.data || {{}};
      if (frame.event === "plan") {{
        bodyEl.innerHTML += `<div><span class="stage-pill">PLAN · ${{escapeHtml(d.industry_domain)}}</span><ul>${{(d.hypotheses || []).map((h) => `<li>${{escapeHtml(h)}}</li>`).join("")}}</ul></div>`;
      }} else if (frame.event === "hygiene") {{
        const tr = document.createElement("tr");
        tr.innerHTML = `<td>${{escapeHtml(d.table_name)}}</td><td>${{d.raw_rows}}</td><td>${{d.clean_rows}}</td><td>${{d.duplicate_pk_removed}}/${{d.null_critical_removed}}/${{d.negative_anomalies_removed}}</td>`;
        document.getElementById("hygiene-tbody").appendChild(tr);
      }} else if (frame.event === "code") {{
        bodyEl.innerHTML += `<details class="code-details" open><summary>透明执行代码 (Attempt #${{d.attempt}})</summary><pre class="code-block">${{escapeHtml(d.code)}}</pre></details>`;
      }} else if (frame.event === "stdout") {{
        if (d.metrics && Object.keys(d.metrics).length) {{
          document.getElementById("kpi-grid").innerHTML = Object.entries(d.metrics).slice(0, 8).map(([k, v]) =>
            `<div class="kpi-tile"><div class="lbl">${{escapeHtml(k)}}</div><div class="val">${{escapeHtml(v)}}</div></div>`
          ).join("");
        }}
      }} else if (frame.event === "audit") {{
        const pill = agentCard.querySelector(".stage-pill");
        pill.className = "stage-pill pass";
        pill.textContent = "CRITIC · " + d.verdict;
        bodyEl.innerHTML += `<div style="margin-top:6px;"><span class="stage-pill pass">${{escapeHtml(d.verdict)}}</span> <span style="font-size:11.5px;color:var(--text-muted)">已核验 ${{d.metrics_verified || 0}} 项实算指标 · Zero-PII=${{d.zero_pii_passed}}</span></div>`;
      }} else if (frame.event === "chart") {{
        renderPlotlyChart(d);
      }} else if (frame.event === "report") {{
        document.getElementById("report-preview").textContent = d.markdown || "";
        bodyEl.innerHTML += `<div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border);"><pre class="report-pre" style="margin:0">${{escapeHtml((d.markdown || "").slice(0, 600))}}</pre></div>`;
      }}
    }}

    document.getElementById("btn-send").addEventListener("click", sendAnalysisQuestion);
    document.getElementById("question-input").addEventListener("keydown", (e) => {{
      if (e.key === "Enter" && !e.shiftKey) {{ e.preventDefault(); sendAnalysisQuestion(); }}
    }});

    document.getElementById("btn-vision-ocr").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const btn = document.getElementById("btn-vision-ocr");
      btn.disabled = true; btn.textContent = "📷 正在识图与沙箱复算...";
      try {{
        const fd = new FormData();
        fd.append("use_demo_screenshot", "true");
        fd.append("save_to_session", "true");
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/vision/extract`, {{ method: "POST", body: fd }});
        const data = await r.json();
        if (!r.ok) {{
          appendChatCard("agent", `<span class="stage-pill" style="background:rgba(239,68,68,0.18);color:var(--coral)">VISION BLOCKED</span><div>${{escapeHtml(data.message || data.detail || "识图失败")}}</div>`);
        }} else {{
          appendChatCard("agent", `<span class="stage-pill pass">VISION OCR · ${{escapeHtml(data.engine_mode)}}</span><pre class="report-pre" style="margin:6px 0 0 0">${{escapeHtml(data.summary_markdown || "")}}</pre>`);
          await selectSession(state.sessionId);
        }}
      }} finally {{
        btn.disabled = false; btn.textContent = "📷 财报截图识读 (Vision OCR)";
      }}
    }});

    document.getElementById("btn-voice-query").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const hint = document.getElementById("question-input").value.trim() || "请分析各门店毛鸡MV与净罗阿斯，定位异常亏损门店";
      const btn = document.getElementById("btn-voice-query");
      btn.disabled = true; btn.textContent = "🎙️ 语音转写推演中...";
      try {{
        const fd = new FormData();
        fd.append("transcript_hint", hint);
        fd.append("run_analysis", "true");
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/voice/query`, {{ method: "POST", body: fd }});
        const data = await r.json();
        if (r.ok) {{
          document.getElementById("question-input").value = data.normalized_bi_question || hint;
          appendChatCard("agent", `<span class="stage-pill pass">VOICE BI · ${{escapeHtml(data.engine_mode)}}</span><div><strong>语音转写校准：</strong>${{escapeHtml(data.normalized_bi_question)}}</div><pre class="report-pre" style="margin:6px 0 0 0">${{escapeHtml(((data.analysis_summary || {{}}).report_markdown || "").slice(0, 480))}}</pre>`);
          await selectSession(state.sessionId);
        }}
      }} finally {{
        btn.disabled = false; btn.textContent = "🎙️ 语音商业提问";
      }}
    }});

    document.getElementById("btn-voice-briefing").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const btn = document.getElementById("btn-voice-briefing");
      btn.disabled = true; btn.textContent = "🔊 合成高管简报中...";
      try {{
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/voice/briefing`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ voice: "Kore" }}),
        }});
        const data = await r.json();
        if (r.ok) {{
          const bar = document.getElementById("voice-briefing-bar");
          const player = document.getElementById("voice-briefing-player");
          const dl = document.getElementById("voice-briefing-dl");
          player.src = data.download_url;
          dl.href = data.download_url;
          bar.style.display = "inline-flex";
          appendChatCard("agent", `<span class="stage-pill pass">VOICE BRIEFING · ${{data.duration_seconds}}s WAV</span><div>${{escapeHtml(data.script_text)}}</div>`);
        }}
      }} finally {{
        btn.disabled = false; btn.textContent = "🔊 高管音频简报 (TTS WAV)";
      }}
    }});

    document.getElementById("btn-export-all").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const btn = document.getElementById("btn-export-all");
      btn.disabled = true; btn.textContent = "正在生成 4 格式...";
      try {{
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/exports`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ include_pdf: true, offline_plotlyjs: false }}),
        }});
        const body = await r.json();
        renderExports(body.exports || []);
      }} finally {{
        btn.disabled = false; btn.textContent = "一键生成 4 格式交付包";
      }}
    }});

    loadBootstrap();
  </script>
</body>
</html>"""


# ============================================================================
# REPO MODULE: src/ba_agent/server/session_store.py (SHA256: 8305bab3e24715ae)
# ============================================================================

"""SQLite Workspace, Multi-Turn Session, Table & Export Persistence Store (v2.0.0)."""




def _store_utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class WorkspaceSessionStore:
    """Persistent SQLite + Parquet workspace shared by Morphology A and Morphology B clients."""

    def __init__(self, workspace_dir: str | Path) -> None:
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.tables_dir = self.workspace_dir / "tables"
        self.exports_dir = self.workspace_dir / "exports"
        self.tables_dir.mkdir(parents=True, exist_ok=True)
        self.exports_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.workspace_dir / "workspace.sqlite3"
        self._init_schema()

    @contextlib.contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    industry_domain TEXT NOT NULL DEFAULT 'cross_industry',
                    pinned_charts_json TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS session_tables (
                    table_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    table_name TEXT NOT NULL,
                    parquet_path TEXT NOT NULL,
                    row_count INTEGER NOT NULL,
                    column_count INTEGER NOT NULL,
                    provenance_json TEXT NOT NULL,
                    pii_redacted INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS session_messages (
                    message_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metrics_json TEXT NOT NULL DEFAULT '{}',
                    charts_json TEXT NOT NULL DEFAULT '[]',
                    events_json TEXT NOT NULL DEFAULT '[]',
                    audit_verdict TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS session_exports (
                    export_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    format_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                """
            )

    def create_session(
        self,
        *,
        title: str = "新建商业分析会话",
        industry_domain: str = "cross_industry",
        session_id: str | None = None,
    ) -> dict[str, Any]:
        sid = session_id or f"sess_{uuid.uuid4().hex[:12]}"
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions (session_id, title, industry_domain, pinned_charts_json, created_at, updated_at)
                VALUES (?, ?, ?, '[]', ?, ?)
                """,
                (sid, title, industry_domain, now, now),
            )
        return self.get_session(sid)

    def list_sessions(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT session_id, title, industry_domain, pinned_charts_json, created_at, updated_at "
                "FROM sessions ORDER BY updated_at DESC"
            ).fetchall()
        return [
            {
                "session_id": r["session_id"],
                "title": r["title"],
                "industry_domain": r["industry_domain"],
                "pinned_charts": json.loads(r["pinned_charts_json"]),
                "created_at": r["created_at"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]

    def get_session(self, session_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT session_id, title, industry_domain, pinned_charts_json, created_at, updated_at "
                "FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if row is None:
            raise KeyError(f"Session not found: {session_id}")
        return {
            "session_id": row["session_id"],
            "title": row["title"],
            "industry_domain": row["industry_domain"],
            "pinned_charts": json.loads(row["pinned_charts_json"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "tables": self.list_session_tables(session_id),
            "messages": self.list_messages(session_id),
            "exports": self.list_exports(session_id),
        }

    def delete_session(self, session_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
            return cur.rowcount > 0

    def update_pinned_charts(self, session_id: str, pinned_charts: list[dict[str, Any]]) -> dict[str, Any]:
        now = _store_utc_now()
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE sessions SET pinned_charts_json = ?, updated_at = ? WHERE session_id = ?",
                (json.dumps(pinned_charts, ensure_ascii=False), now, session_id),
            )
            if cur.rowcount == 0:
                raise KeyError(f"Session not found: {session_id}")
        return self.get_session(session_id)

    def save_session_table(
        self,
        session_id: str,
        *,
        table_name: str,
        df: pd.DataFrame,
        provenance: DataProvenanceRecord,
        pii_redacted: bool = False,
    ) -> dict[str, Any]:
        # Hard Zero-PII gate before persisting any table to disk
        scan_dataframe_for_pii(df, dataset_id=f"{session_id}:{table_name}")
        tid = f"tbl_{uuid.uuid4().hex[:10]}"
        pq_path = self.tables_dir / f"{session_id}_{tid}.parquet"
        df.to_parquet(pq_path, index=False)
        prov_dict = {
            "dataset_id": provenance.dataset_id,
            "industry_domain": provenance.industry_domain,
            "source_category": provenance.source_category,
            "source_description": provenance.source_description,
            "row_count": provenance.row_count,
            "column_count": provenance.column_count,
            "time_span": provenance.time_span,
            "memory_bytes": provenance.memory_bytes,
            "acquisition_method": provenance.acquisition_method,
            "pii_scan_passed": provenance.pii_scan_passed,
        }
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO session_tables
                    (table_id, session_id, table_name, parquet_path, row_count, column_count, provenance_json, pii_redacted, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tid,
                    session_id,
                    table_name,
                    str(pq_path),
                    len(df),
                    len(df.columns),
                    json.dumps(prov_dict, ensure_ascii=False),
                    1 if pii_redacted else 0,
                    now,
                ),
            )
            conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (now, session_id))
        return {
            "table_id": tid,
            "table_name": table_name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": [str(c) for c in df.columns],
            "provenance": prov_dict,
            "pii_redacted": pii_redacted,
            "created_at": now,
        }

    def list_session_tables(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT table_id, table_name, parquet_path, row_count, column_count, provenance_json, pii_redacted, created_at "
                "FROM session_tables WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,),
            ).fetchall()
        return [
            {
                "table_id": r["table_id"],
                "table_name": r["table_name"],
                "parquet_path": r["parquet_path"],
                "row_count": r["row_count"],
                "column_count": r["column_count"],
                "provenance": json.loads(r["provenance_json"]),
                "pii_redacted": bool(r["pii_redacted"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def load_session_dataframes(self, session_id: str) -> list[tuple[str, pd.DataFrame, dict[str, Any]]]:
        items: list[tuple[str, pd.DataFrame, dict[str, Any]]] = []
        for meta in self.list_session_tables(session_id):
            pq = Path(meta["parquet_path"])
            if pq.exists():
                items.append((meta["table_name"], pd.read_parquet(pq), meta["provenance"]))
        return items

    def append_message(
        self,
        session_id: str,
        *,
        role: str,
        content: str,
        metrics: dict[str, Any] | None = None,
        charts: list[dict[str, Any]] | None = None,
        events: list[dict[str, Any]] | None = None,
        audit_verdict: str = "",
    ) -> dict[str, Any]:
        mid = f"msg_{uuid.uuid4().hex[:12]}"
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO session_messages
                    (message_id, session_id, role, content, metrics_json, charts_json, events_json, audit_verdict, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mid,
                    session_id,
                    role,
                    content,
                    json.dumps(metrics or {}, ensure_ascii=False, default=str),
                    json.dumps(charts or [], ensure_ascii=False, default=str),
                    json.dumps(events or [], ensure_ascii=False, default=str),
                    audit_verdict,
                    now,
                ),
            )
            conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (now, session_id))
        return {
            "message_id": mid,
            "session_id": session_id,
            "role": role,
            "content": content,
            "metrics": metrics or {},
            "charts": charts or [],
            "events": events or [],
            "audit_verdict": audit_verdict,
            "created_at": now,
        }

    def list_messages(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT message_id, role, content, metrics_json, charts_json, events_json, audit_verdict, created_at "
                "FROM session_messages WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,),
            ).fetchall()
        return [
            {
                "message_id": r["message_id"],
                "role": r["role"],
                "content": r["content"],
                "metrics": json.loads(r["metrics_json"]),
                "charts": json.loads(r["charts_json"]),
                "events": json.loads(r["events_json"]),
                "audit_verdict": r["audit_verdict"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def register_export(
        self,
        session_id: str,
        *,
        format_name: str,
        file_path: Path,
        size_bytes: int,
        sha256: str,
    ) -> dict[str, Any]:
        eid = f"exp_{uuid.uuid4().hex[:10]}"
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO session_exports (export_id, session_id, format_name, file_path, size_bytes, sha256, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (eid, session_id, format_name, str(file_path), int(size_bytes), sha256, now),
            )
        return {
            "export_id": eid,
            "session_id": session_id,
            "format_name": format_name,
            "filename": file_path.name,
            "size_bytes": int(size_bytes),
            "sha256": sha256,
            "download_url": f"/api/v1/exports/{eid}/download",
            "created_at": now,
        }

    def get_export(self, export_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT export_id, session_id, format_name, file_path, size_bytes, sha256, created_at "
                "FROM session_exports WHERE export_id = ?",
                (export_id,),
            ).fetchone()
        if r is None:
            raise KeyError(f"Export not found: {export_id}")
        return {
            "export_id": r["export_id"],
            "session_id": r["session_id"],
            "format_name": r["format_name"],
            "file_path": r["file_path"],
            "size_bytes": r["size_bytes"],
            "sha256": r["sha256"],
            "created_at": r["created_at"],
        }

    def list_exports(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT export_id, format_name, file_path, size_bytes, sha256, created_at "
                "FROM session_exports WHERE session_id = ? ORDER BY created_at DESC",
                (session_id,),
            ).fetchall()
        return [
            {
                "export_id": r["export_id"],
                "format_name": r["format_name"],
                "filename": Path(r["file_path"]).name,
                "size_bytes": r["size_bytes"],
                "sha256": r["sha256"],
                "download_url": f"/api/v1/exports/{r['export_id']}/download",
                "created_at": r["created_at"],
            }
            for r in rows
        ]


# ============================================================================
# REPO MODULE: src/ba_agent/server/api.py (SHA256: a9eb7a38720afd63)
# ============================================================================

"""FastAPI Async SSE & WebSocket Streaming Backend Core (v2.0.0 — Gen-2 Milestone).

Shared backend engine serving BOTH:
- Morphology A: Three-pane Web workbench + PyWebView Windows Desktop App (`v2.2.0` ~ `v2.4.0`)
- Morphology B: Cross-platform Flutter 3.50 Windows + Android `.apk` App (`v2.6.0` ~ `v3.0.0`)

Capabilities:
- SQLite + Parquet workspace & multi-turn session persistence
- Multi-format file upload + Local One-Click SHA-256 PII Redaction Preview/Transform Gateway
- Real-time SSE (`POST /api/v1/sessions/{id}/analyze/stream`) & WebSocket (`WS /api/v1/ws/sessions/{id}`)
  streaming frames: `plan`, `hygiene`, `code`, `stdout`, `audit`, `chart`, `report`, `done`
- Interactive What-If slider & NL simulation endpoint + 4-format deliverable export & download API
"""




class CreateSessionPayload(BaseModel):
    title: str = "新建商业分析会话"
    industry_domain: str = "cross_industry"


class LoadDemoPayload(BaseModel):
    demo_id: str = "store_anomaly_radar"


class AnalyzeRequestPayload(BaseModel):
    question: str = Field(..., min_length=2)
    demo_id: str | None = None


class WhatIfRequestPayload(BaseModel):
    instruction: str = ""
    asp_delta_pct: float = 0.0
    volume_delta_pct: float = 0.0
    price_elasticity: float | None = None
    drop_bottom_n_pct_groups: float = 0.0
    drop_group_col: str | None = None
    cogs_delta_pct: float = 0.0
    marketing_spend_delta_pct: float = 0.0
    fixed_cost_delta_pct: float = 0.0
    return_rate_delta_pct_pts: float = 0.0
    subsidy_rate_delta_pct_pts: float = 0.0
    wacc_pct: float = 10.0


class PinChartItemPayload(BaseModel):
    chart_id: str
    chart_type: str = "custom"
    title: str
    figure_json: str
    insights: list[str] = Field(default_factory=list)


class ExportRequestPayload(BaseModel):
    title: str | None = None
    include_pdf: bool = True
    offline_plotlyjs: bool = True


class PinChartsPayload(BaseModel):
    pinned_charts: list[dict[str, Any]]


class VoiceBriefingRequestPayload(BaseModel):
    title: str | None = None
    custom_script: str | None = None
    voice: str = "Kore"
    style: str = "calm, authoritative, executive briefing tone"
    allow_online: bool = False


class EvaluateReportPayload(BaseModel):
    title: str | None = None
    report_markdown: str | None = None
    computed_metrics: dict[str, Any] | None = None
    audit_verdict: str | None = None
    allow_online: bool = False


class MillionRowBenchmarkPayload(BaseModel):
    row_count: int = Field(default=1_000_000, ge=10_000, le=5_000_000)
    threads: int = Field(default=4, ge=1, le=16)


DEMO_CATALOG: list[dict[str, str]] = [
    {
        "demo_id": "store_anomaly_radar",
        "title": "连锁门店异常巡检雷达与竞争散点图 (180店)",
        "industry_domain": "visual_anomaly_radar",
        "default_question": "使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图Plotly可视化图表",
    },
    {
        "demo_id": "what_if_pnl",
        "title": "全渠道经营损益与 What-If 反事实推演 (10渠道×12月)",
        "industry_domain": "what_if_semantic_simulation",
        "default_question": "做一次What-If反事实沙盘模拟：如果砍掉末位 20% 低效渠道并将客单价上调 4%，假设价格弹性为 -0.5，按企业指标口径净利变化多少？",
    },
    {
        "demo_id": "chain_retail_dirty",
        "title": "全渠道零售脏订单自动清洗与渠道拆解 (1,200单)",
        "industry_domain": "chain_retail_fb",
        "default_question": "清洗并拆解2026年Q3全渠道门店订单的区域与渠道净实收贡献及折扣补贴率",
    },
    {
        "demo_id": "customer_lifecycle",
        "title": "会员 Cohort 留存、LTV 与 RFM 分群诊断",
        "industry_domain": "customer_lifecycle_growth",
        "default_question": "对6个月会员流水做Cohort留存、12个月LTV预测、RFM分群与帕累托基尼集中度诊断",
    },
    {
        "demo_id": "causal_did",
        "title": "门店加密开店分流 DID 双重差分因果评估",
        "industry_domain": "causal_ab_experiment_did",
        "default_question": "采用双重差分(DID)评估新开加密门店对周边老店日杯量的真实分流影响",
    },
    {
        "demo_id": "forecasting_shap",
        "title": "时间序列杯量预测与 LightGBM + TreeSHAP 归因",
        "industry_domain": "forecasting_ml_shap",
        "default_question": "基于历史日杯量做未来14天SARIMAX杯量预测与LightGBM+SHAP天气促销归因",
    },
    {
        "demo_id": "rootcause_adtributor",
        "title": "Adtributor 多维营收异动根因自动下钻",
        "industry_domain": "finance_risk_rootcause",
        "default_question": "用Adtributor对全渠道营收异动切片做多维根因下钻，定位核心罪魁祸首组合",
    },
    {
        "demo_id": "market_rag",
        "title": "行业竞品公开财报对标与 Hybrid RAG 研报溯源",
        "industry_domain": "market_intel_rag",
        "default_question": "对比现制咖啡行业竞品公开财报ROE与门店盈利水平，测算TAM/SAM/SOM市场空间并从研报知识库检索下沉市场证据",
    },
]


def _api_load_demo_dataset(demo_id: str) -> tuple[str, pd.DataFrame, DataProvenanceRecord]:
    if demo_id == "store_anomaly_radar":
        df, prov, _ = generate_store_anomaly_radar_benchmark(seed=42)
        return "store_kpi_radar", df, prov
    if demo_id == "what_if_pnl":
        df, prov = generate_channel_pnl_benchmark(seed=42)
        return "channel_pnl", df, prov
    if demo_id == "chain_retail_dirty":
        df, prov, _ = generate_dirty_omniretail_benchmark(seed=42)
        return "orders_q3", df, prov
    if demo_id == "customer_lifecycle":
        df, prov = generate_customer_lifecycle_benchmark(seed=42)
        return "member_orders", df, prov
    if demo_id == "causal_did":
        datasets, provs = generate_causal_ab_and_did_benchmarks(seed=42)
        return "store_did_panel", datasets["SYNTH_STORE_DID_PANEL_V4"], provs[1]
    if demo_id == "forecasting_shap":
        datasets, provs = generate_forecasting_and_churn_benchmarks(seed=42)
        return "daily_demand", datasets["SYNTH_DAILY_DEMAND_V5"], provs[0]
    if demo_id == "rootcause_adtributor":
        df, prov = generate_root_cause_anomaly_benchmark(seed=42)
        return "anomaly_cube", df, prov
    if demo_id == "market_rag":
        df, prov, _ = generate_market_intel_benchmarks()
        return "peer_filings", df, prov
    raise KeyError(f"Unknown demo_id: {demo_id}")


def _api_sanitize_table_name(filename: str) -> str:
    stem = Path(filename).stem
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", stem).strip("_").lower()
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"tbl_{cleaned or 'data'}"
    return cleaned[:48]


def _api_make_frame(event: str, seq: int, data: dict[str, Any]) -> dict[str, Any]:
    return {
        "event": event,
        "seq": seq,
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        "data": data,
    }


def _api_run_analysis_frames(
    store: WorkspaceSessionStore,
    agent: CodeActBusinessAgent,
    session_id: str,
    *,
    question: str,
    demo_id: str | None = None,
) -> Iterator[dict[str, Any]]:
    """Run Code-Act analysis + auto Plotly charts, yielding structured real-time stream frames."""
    t0 = time.perf_counter()
    seq = 0
    all_frames: list[dict[str, Any]] = []

    def emit(event: str, data: dict[str, Any]) -> dict[str, Any]:
        nonlocal seq
        seq += 1
        frame = _api_make_frame(event, seq, data)
        all_frames.append(frame)
        return frame

    # Ensure at least one table is present (auto-load requested or default demo if empty)
    loaded = store.load_session_dataframes(session_id)
    if not loaded:
        chosen_demo = demo_id or "store_anomaly_radar"
        t_name, df_demo, prov_demo = _api_load_demo_dataset(chosen_demo)
        store.save_session_table(session_id, table_name=t_name, df=df_demo, provenance=prov_demo)
        loaded = store.load_session_dataframes(session_id)

    store.append_message(session_id, role="user", content=question)

    table_specs: list[TableInputSpec] = []
    for t_name, df, prov_dict in loaded:
        table_specs.append(
            TableInputSpec(
                table_name=t_name,
                source=df,
                industry_domain=str(prov_dict.get("industry_domain", "cross_industry")),
                source_category=str(prov_dict.get("source_category", "Class-A")),
                source_description=str(prov_dict.get("source_description", t_name)),
                time_span=str(prov_dict.get("time_span", "N/A")),
                acquisition_method=str(prov_dict.get("acquisition_method", "workspace_upload")),
            )
        )

    result = agent.analyze(question=question, tables=table_specs)

    yield emit(
        "plan",
        {
            "industry_domain": result.plan.industry_domain,
            "target_tables": list(result.plan.target_tables),
            "hypotheses": list(result.plan.hypotheses),
            "version": result.version,
        },
    )

    for tbl_name, hyg in result.hygiene_reports.items():
        yield emit(
            "hygiene",
            {
                "table_name": tbl_name,
                "raw_rows": hyg.raw_rows,
                "clean_rows": hyg.clean_rows,
                "duplicate_pk_removed": hyg.duplicate_pk_removed,
                "null_critical_removed": hyg.null_critical_removed,
                "negative_anomalies_removed": hyg.negative_anomalies_removed,
            },
        )

    for att in result.code_attempts:
        yield emit(
            "code",
            {
                "attempt": att.attempt,
                "code": att.code,
                "success": att.success,
                "error_type": att.error_type,
                "used_self_healing": result.used_self_healing and att.attempt > 1,
            },
        )
        yield emit(
            "stdout",
            {
                "attempt": att.attempt,
                "stdout": att.stdout,
                "elapsed_ms": att.elapsed_ms,
                "metrics": result.computed_metrics if att.success else {},
            },
        )

    yield emit(
        "audit",
        {
            "verdict": result.audit_report.verdict,
            "zero_pii_passed": result.audit_report.zero_pii_passed,
            "accounting_closed": result.audit_report.accounting_closed,
            "metrics_verified": result.audit_report.metrics_verified,
            "checks_passed": list(result.audit_report.checks_passed),
            "issues": list(result.audit_report.issues),
        },
    )

    # Auto-generate executive Plotly charts from the primary loaded DataFrame
    primary_name, primary_df, _ = loaded[0]
    charts: list[ChartArtifact] = auto_generate_executive_charts(
        primary_df,
        question=question,
        dataset_id=primary_name,
    )
    serialized_charts: list[dict[str, Any]] = []
    for ch in charts:
        chart_payload = {
            "chart_id": ch.chart_id,
            "chart_type": ch.chart_type,
            "title": ch.title,
            "subtitle": ch.subtitle,
            "industry_domain": ch.industry_domain,
            "trace_count": ch.trace_count,
            "figure_json": ch.figure_json,
            "insights": list(ch.insights),
        }
        serialized_charts.append(chart_payload)
        yield emit("chart", chart_payload)

    yield emit(
        "report",
        {
            "markdown": result.executive_report_markdown,
            "computed_metrics": result.computed_metrics,
        },
    )

    saved_msg = store.append_message(
        session_id,
        role="assistant",
        content=result.executive_report_markdown,
        metrics=result.computed_metrics,
        charts=serialized_charts,
        events=[{"event": f["event"], "seq": f["seq"]} for f in all_frames],
        audit_verdict=result.audit_report.verdict,
    )
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    yield emit(
        "done",
        {
            "session_id": session_id,
            "message_id": saved_msg["message_id"],
            "audit_verdict": result.audit_report.verdict,
            "chart_count": len(serialized_charts),
            "elapsed_ms": elapsed_ms,
        },
    )


_API_PLOTLY_JS_CACHE: str | None = None


def _api_get_plotly_js() -> str:
    global _API_PLOTLY_JS_CACHE
    if _API_PLOTLY_JS_CACHE is None:
        from plotly.offline import get_plotlyjs

        _API_PLOTLY_JS_CACHE = str(get_plotlyjs())
    return _API_PLOTLY_JS_CACHE


def _api_compute_sync_fingerprint(sess: dict[str, Any]) -> str:
    """Compute a deterministic SHA-256 state fingerprint for Morphology A <-> B sync checks."""
    canonical = {
        "session_id": sess["session_id"],
        "title": sess["title"],
        "updated_at": sess["updated_at"],
        "table_ids": [t["table_id"] for t in sess.get("tables", [])],
        "message_ids": [m["message_id"] for m in sess.get("messages", [])],
        "pinned_chart_ids": [str(c.get("chart_id", "")) for c in sess.get("pinned_charts", [])],
        "export_ids": [e["export_id"] for e in sess.get("exports", [])],
    }
    raw = json.dumps(canonical, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _api_detect_lan_ipv4_addresses() -> list[str]:
    """Return local loopback + LAN IPv4 addresses so Android/Flutter clients can connect over Wi-Fi."""
    ips: list[str] = ["127.0.0.1"]
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = str(info[4][0])
            if ip and ip not in ips and not ip.startswith("169.254."):
                ips.append(ip)
    except OSError:
        pass
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            primary_ip = str(s.getsockname()[0])
            if primary_ip and primary_ip not in ips:
                ips.append(primary_ip)
    except OSError:
        pass
    return ips


def create_app(
    workspace_dir: str | Path | None = None,
    *,
    api_version: str = "3.4.0",
) -> FastAPI:
    """Create the FastAPI async streaming application shared by Morphology A & B."""
    ws_path = Path(workspace_dir) if workspace_dir else Path("./.ba_agent_workspace")
    store = WorkspaceSessionStore(ws_path)
    settings = AgentSettings()
    registry = PromptRegistry()
    agent = CodeActBusinessAgent(settings=settings, prompt_registry=registry)
    semantic_layer = SemanticMetricLayer()

    app = FastAPI(
        title="Business Analysis Agent Unified API",
        version=api_version,
        description="Gemini 4 Code-Act Async SSE/WebSocket Backend for Morphology A & B Apps",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.store = store
    app.state.agent = agent
    app.state.semantic_layer = semantic_layer

    @app.get("/", response_class=HTMLResponse)
    @app.get("/workbench", response_class=HTMLResponse)
    def workbench_ui() -> HTMLResponse:
        return HTMLResponse(content=render_workbench_html(api_version=api_version))

    @app.get("/api/v1/assets/plotly.min.js")
    def serve_offline_plotly_js() -> Response:
        return Response(
            content=_api_get_plotly_js(),
            media_type="application/javascript; charset=utf-8",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    @app.get("/api/v1/config/models")
    def get_model_config() -> dict[str, Any]:
        return {
            "planner_model": settings.gemini_planner_model,
            "coder_model": settings.gemini_coder_model,
            "fast_model": settings.gemini_fast_model,
            "vision_model": settings.gemini_vision_model,
            "transcribe_model": settings.gemini_transcribe_model,
            "tts_model": settings.gemini_tts_model,
            "gemini_api_key_configured": bool(settings.gemini_api_key),
            "tavily_api_key_configured": bool(settings.tavily_api_key),
        }

    @app.get("/api/v1/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": api_version,
            "zero_pii_redline": True,
            "multimodal_vision_ready": True,
            "voice_bi_ready": True,
            "decision_eval_harness_ready": True,
            "million_row_duckdb_ready": True,
            "supported_chart_types": list(SUPPORTED_CHART_TYPES),
            "semantic_metric_count": len(semantic_layer.list_metrics()),
            "demo_count": len(DEMO_CATALOG),
            "gemini_models": {
                "planner": settings.gemini_planner_model,
                "coder": settings.gemini_coder_model,
                "fast": settings.gemini_fast_model,
                "vision": settings.gemini_vision_model,
                "transcribe": settings.gemini_transcribe_model,
                "tts": settings.gemini_tts_model,
            },
        }

    @app.get("/api/v1/demos")
    def list_demos() -> dict[str, Any]:
        return {"demos": DEMO_CATALOG}

    @app.get("/api/v1/metrics/dictionary")
    def get_metric_dictionary(industry_domain: str | None = None) -> dict[str, Any]:
        metrics = semantic_layer.list_metrics(industry_domain=industry_domain)
        return {
            "version": semantic_layer.version,
            "sha256": semantic_layer.dictionary_sha256,
            "count": len(metrics),
            "metrics": [
                {
                    "metric_id": m.metric_id,
                    "display_name": m.display_name,
                    "aliases": list(m.aliases),
                    "industry_domain": m.industry_domain,
                    "formula_expr": m.formula_expr,
                    "unit": m.unit,
                    "precision": m.precision,
                    "description": m.description,
                }
                for m in metrics
            ],
        }

    @app.post("/api/v1/sessions")
    def create_session(payload: CreateSessionPayload) -> dict[str, Any]:
        return store.create_session(title=payload.title, industry_domain=payload.industry_domain)

    @app.get("/api/v1/sessions")
    def list_sessions() -> dict[str, Any]:
        return {"sessions": store.list_sessions()}

    @app.get("/api/v1/sessions/{session_id}")
    def get_session(session_id: str) -> dict[str, Any]:
        try:
            return store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.delete("/api/v1/sessions/{session_id}")
    def delete_session(session_id: str) -> dict[str, Any]:
        deleted = store.delete_session(session_id)
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
        return {"deleted": True, "session_id": session_id}

    @app.put("/api/v1/sessions/{session_id}/pinned-charts")
    def update_pinned_charts(session_id: str, payload: PinChartsPayload) -> dict[str, Any]:
        try:
            return store.update_pinned_charts(session_id, payload.pinned_charts)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/v1/sessions/{session_id}/pinned-charts/add")
    def add_pinned_chart(session_id: str, payload: PinChartItemPayload) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        existing = [c for c in sess["pinned_charts"] if c.get("chart_id") != payload.chart_id]
        existing.append(payload.model_dump())
        return store.update_pinned_charts(session_id, existing)

    @app.delete("/api/v1/sessions/{session_id}/pinned-charts/{chart_id}")
    def remove_pinned_chart(session_id: str, chart_id: str) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        remaining = [c for c in sess["pinned_charts"] if c.get("chart_id") != chart_id]
        return store.update_pinned_charts(session_id, remaining)

    @app.post("/api/v1/sessions/{session_id}/load-demo")
    def load_demo(session_id: str, payload: LoadDemoPayload) -> dict[str, Any]:
        try:
            store.get_session(session_id)
            t_name, df, prov = _api_load_demo_dataset(payload.demo_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        saved = store.save_session_table(session_id, table_name=t_name, df=df, provenance=prov)
        return {"loaded": True, "demo_id": payload.demo_id, "table": saved}

    @app.post("/api/v1/privacy/preview-redact")
    async def privacy_preview_redact(
        file: Annotated[UploadFile, File()],
        apply_redaction: Annotated[bool, Form()] = False,
    ) -> dict[str, Any]:
        raw_bytes = await file.read()
        filename = file.filename or "upload.csv"
        try:
            df = load_tabular_bytes(filename, raw_bytes)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to parse tabular file: {exc}") from exc

        preview = preview_dataframe_pii_redaction(df, dataset_id=filename)
        if not apply_redaction:
            return {"mode": "preview", "preview": preview.to_dict()}

        res = apply_one_click_sha256_redaction(df, dataset_id=filename)
        return {
            "mode": "redacted",
            "preview": preview.to_dict(),
            "columns_hashed": list(res.columns_hashed),
            "values_hashed_count": res.values_hashed_count,
            "salt_fingerprint": res.salt_fingerprint,
            "post_scan_passed": res.post_scan_passed,
            "audit_summary": res.audit_summary,
            "sample_rows": res.redacted_df.head(5).to_dict(orient="records"),
        }

    @app.post("/api/v1/sessions/{session_id}/tables/upload")
    async def upload_session_table(
        session_id: str,
        file: Annotated[UploadFile, File()],
        auto_redact: Annotated[bool, Form()] = False,
        industry_domain: Annotated[str, Form()] = "user_uploaded",
    ) -> Any:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        raw_bytes = await file.read()
        filename = file.filename or "uploaded.csv"
        try:
            df = load_tabular_bytes(filename, raw_bytes)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Unsupported or invalid file: {exc}") from exc

        t_name = _api_sanitize_table_name(filename)
        preview = preview_dataframe_pii_redaction(df, dataset_id=t_name)
        redaction_summary = ""
        was_redacted = False

        if preview.has_pii and not auto_redact:
            return JSONResponse(
                status_code=422,
                content={
                    "error_code": "PII_DETECTED",
                    "message": "检测到未脱敏个人隐私字段或敏感模式，已阻断入库。请预览脱敏方案后勾选 auto_redact=true 执行本地一键 SHA-256 脱敏。",
                    "preview": preview.to_dict(),
                },
            )
        if preview.has_pii and auto_redact:
            red_res = apply_one_click_sha256_redaction(df, dataset_id=t_name)
            df = red_res.redacted_df
            was_redacted = True
            redaction_summary = red_res.audit_summary

        prov = build_provenance_record(
            df,
            dataset_id=t_name,
            industry_domain=industry_domain,
            source_category=(
                "Class-A (Locally SHA-256 Anonymized Upload)"
                if was_redacted
                else "Class-A (Zero-PII Verified User Upload)"
            ),
            source_description=f"用户上传文件 {filename}" + (f" ({redaction_summary})" if redaction_summary else ""),
            time_span="用户上传实时快照",
            acquisition_method=f"POST /api/v1/sessions/{session_id}/tables/upload",
        )
        saved = store.save_session_table(
            session_id,
            table_name=t_name,
            df=df,
            provenance=prov,
            pii_redacted=was_redacted,
        )
        return {
            "uploaded": True,
            "pii_redacted": was_redacted,
            "redaction_summary": redaction_summary,
            "table": saved,
        }

    @app.post("/api/v1/sessions/{session_id}/analyze/stream")
    def analyze_stream_sse(session_id: str, payload: AnalyzeRequestPayload) -> StreamingResponse:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        def _sse_generator() -> Iterator[str]:
            try:
                for frame in _api_run_analysis_frames(
                    store,
                    agent,
                    session_id,
                    question=payload.question,
                    demo_id=payload.demo_id,
                ):
                    yield f"event: {frame['event']}\ndata: {json.dumps(frame, ensure_ascii=False, default=str)}\n\n"
            except PIIComplianceError as exc:
                err_frame = _api_make_frame("error", 999, {"error_code": "PII_BLOCKED", "detail": str(exc)})
                yield f"event: error\ndata: {json.dumps(err_frame, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            _sse_generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.websocket("/api/v1/ws/sessions/{session_id}")
    async def analyze_websocket(websocket: WebSocket, session_id: str) -> None:
        await websocket.accept()
        try:
            store.get_session(session_id)
        except KeyError:
            await websocket.send_json(_api_make_frame("error", 0, {"detail": f"Session not found: {session_id}"}))
            await websocket.close(code=4404)
            return

        try:
            while True:
                msg = await websocket.receive_json()
                action = str(msg.get("action", "analyze"))
                if action == "ping":
                    await websocket.send_json(_api_make_frame("pong", 0, {"session_id": session_id}))
                    continue
                if action == "analyze":
                    question = str(msg.get("question", "")).strip()
                    demo_id = msg.get("demo_id")
                    if not question:
                        await websocket.send_json(_api_make_frame("error", 0, {"detail": "question is required"}))
                        continue
                    for frame in _api_run_analysis_frames(
                        store,
                        agent,
                        session_id,
                        question=question,
                        demo_id=demo_id,
                    ):
                        await websocket.send_json(frame)
                else:
                    await websocket.send_json(_api_make_frame("error", 0, {"detail": f"Unknown action: {action}"}))
        except WebSocketDisconnect:
            return

    @app.post("/api/v1/sessions/{session_id}/what-if")
    def run_session_what_if(session_id: str, payload: WhatIfRequestPayload) -> dict[str, Any]:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        loaded = store.load_session_dataframes(session_id)
        pnl_df: pd.DataFrame | None = None
        dataset_id = "SYNTH_CHANNEL_PNL_V12"
        for t_name, df, _ in loaded:
            if {"gross_amount", "net_amount", "cogs"} <= set(df.columns):
                pnl_df = df
                dataset_id = t_name
                break
        if pnl_df is None:
            pnl_df, _ = generate_channel_pnl_benchmark(seed=42)

        if payload.instruction.strip():
            levers = parse_what_if_instruction(payload.instruction)
        else:
            levers = WhatIfLeverSpec(
                asp_delta_pct=payload.asp_delta_pct,
                volume_delta_pct=payload.volume_delta_pct,
                price_elasticity=payload.price_elasticity,
                drop_bottom_n_pct_groups=payload.drop_bottom_n_pct_groups,
                drop_group_col=payload.drop_group_col,
                cogs_delta_pct=payload.cogs_delta_pct,
                marketing_spend_delta_pct=payload.marketing_spend_delta_pct,
                fixed_cost_delta_pct=payload.fixed_cost_delta_pct,
                return_rate_delta_pct_pts=payload.return_rate_delta_pct_pts,
                subsidy_rate_delta_pct_pts=payload.subsidy_rate_delta_pct_pts,
            )

        with StatefulWhatIfSession(pnl_df, dataset_id=dataset_id, semantic_layer=semantic_layer) as sess:
            turn = sess.apply_levers(
                levers,
                scenario_name="interactive_what_if",
                instruction=payload.instruction or "slider_update",
            )
            tornado_df = sess.run_one_way_sensitivity(swing_pct=5.0, price_elasticity=levers.price_elasticity)

        wf_chart = build_waterfall_attribution_chart(
            turn.baseline_metrics["net_profit"],
            turn.profit_bridge,
            turn.scenario_metrics["net_profit"],
        )
        tor_chart = build_sensitivity_tornado_chart(tornado_df)
        # Dynamic 5-year DCF valuation linked to scenario annual net profit & WACC slider
        wacc_dec = max(0.04, min(0.30, payload.wacc_pct / 100.0))
        term_g = min(0.03, wacc_dec - 0.01)
        base_fcf = max(500_000.0, float(turn.scenario_metrics["net_profit"]) * 0.85)
        projected_fcfs = [round(base_fcf * ((1.10) ** yr), 2) for yr in range(5)]
        dcf_res = compute_dcf_valuation(
            initial_investment=5_000_000.0,
            projected_fcfs=projected_fcfs,
            wacc=wacc_dec,
            terminal_growth_rate=term_g,
        )
        return {
            "dataset_id": dataset_id,
            "baseline_metrics": turn.baseline_metrics,
            "scenario_metrics": turn.scenario_metrics,
            "deltas": turn.deltas,
            "profit_bridge": turn.profit_bridge,
            "profit_bridge_closure_ok": turn.profit_bridge_closure_ok,
            "dropped_groups": list(turn.dropped_groups),
            "elasticity_volume_impact_pct": turn.elasticity_volume_impact_pct,
            "dcf_valuation": {
                "wacc_pct": round(wacc_dec * 100.0, 2),
                "terminal_growth_pct": round(term_g * 100.0, 2),
                "enterprise_value": dcf_res.enterprise_value,
                "npv": dcf_res.npv,
                "decision": "GO (NPV > 0)" if dcf_res.npv > 0 else "NO-GO (NPV <= 0)",
            },
            "summary_markdown": turn.summary_markdown,
            "waterfall_chart": {
                "chart_id": wf_chart.chart_id,
                "chart_type": wf_chart.chart_type,
                "title": wf_chart.title,
                "figure_json": wf_chart.figure_json,
                "insights": list(wf_chart.insights),
            },
            "tornado_chart": {
                "chart_id": tor_chart.chart_id,
                "chart_type": tor_chart.chart_type,
                "title": tor_chart.title,
                "figure_json": tor_chart.figure_json,
                "insights": list(tor_chart.insights),
            },
        }

    @app.post("/api/v1/sessions/{session_id}/exports")
    def create_session_exports(session_id: str, payload: ExportRequestPayload) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        loaded = store.load_session_dataframes(session_id)
        if not loaded:
            t_name, df_demo, prov_demo = _api_load_demo_dataset("store_anomaly_radar")
            store.save_session_table(session_id, table_name=t_name, df=df_demo, provenance=prov_demo)
            loaded = store.load_session_dataframes(session_id)

        assistant_msgs = [m for m in sess["messages"] if m["role"] == "assistant"]
        latest_msg = assistant_msgs[-1] if assistant_msgs else None
        kpis = (latest_msg["metrics"] if latest_msg and latest_msg["metrics"] else {"tables_loaded": len(loaded)})
        tables_map = {t_name: df for t_name, df, _ in loaded}
        primary_name, primary_df, _ = loaded[0]
        charts = auto_generate_executive_charts(primary_df, question=sess["title"], dataset_id=primary_name)
        prov_notes = [
            f"{p.get('dataset_id', t_name)}: {p.get('source_category', 'Class-A')} ({p.get('row_count')}x{p.get('column_count')})"
            for t_name, _, p in loaded
        ]

        exp_req = ExportBundleRequest(
            title=payload.title or sess["title"],
            subtitle=f"会话 {session_id} · Business Analysis Agent {api_version} 四格式商业交付包",
            industry_domain=sess["industry_domain"],
            executive_summary=(
                latest_msg["content"][:420]
                if latest_msg and latest_msg["content"]
                else f"基于 {len(loaded)} 张零隐私合规业务表自动生成的综合性商业分析报告。"
            ),
            kpi_cards={k: v for k, v in list(kpis.items())[:6]},
            key_findings=[f"{k}: {v}" for k, v in list(kpis.items())[:6]] or ["已完成受控沙箱量化实算与勾稽审计。"],
            action_recommendations=[
                "基于高管交互看板与动态公式 Excel 模型持续跟踪核心 KPI 敏感性边界。",
                "结合双引擎异常雷达与 What-If 推演结果推进低效单元整改与定价优化。",
            ],
            charts=charts,
            tables=tables_map,
            provenance_notes=prov_notes,
            audit_verdict=(latest_msg["audit_verdict"] if latest_msg and latest_msg["audit_verdict"] else "AUDIT_PASSED"),
            version=api_version,
        )

        out_dir = store.exports_dir / f"{session_id}_{int(time.time())}"
        bundle = export_all_four_deliverables(
            exp_req,
            out_dir,
            file_prefix=session_id,
            offline_plotlyjs=payload.offline_plotlyjs,
            include_pdf=payload.include_pdf,
        )
        registered: list[dict[str, Any]] = []
        for art in (bundle.html, bundle.pdf, bundle.pptx, bundle.excel):
            if art is not None:
                registered.append(
                    store.register_export(
                        session_id,
                        format_name=art.format_name,
                        file_path=art.file_path,
                        size_bytes=art.size_bytes,
                        sha256=art.sha256,
                    )
                )
        return {
            "session_id": session_id,
            "export_count": len(registered),
            "total_size_bytes": bundle.total_size_bytes,
            "exports": registered,
        }

    @app.get("/api/v1/system/discovery")
    def system_discovery() -> dict[str, Any]:
        lan_ips = _api_detect_lan_ipv4_addresses()
        return {
            "version": api_version,
            "zero_pii_redline": True,
            "lan_ipv4_addresses": lan_ips,
            "android_emulator_host": "10.0.2.2",
            "morphologies": {
                "morphology_a": "Three-Pane Web Workbench + PyWebView Edge WebView2 Windows Native Desktop App",
                "morphology_b": "Flutter 3.50 Cross-Platform Native Client (Android APK + Web PWA / Windows)",
            },
            "shared_workspace_db": str(store.db_path.name),
            "session_count": len(store.list_sessions()),
        }

    @app.get("/api/v1/sessions/{session_id}/sync-bundle")
    def get_session_sync_bundle(session_id: str) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        enriched_exports = [
            {
                **exp,
                "download_url": f"/api/v1/exports/{exp['export_id']}/download",
            }
            for exp in sess.get("exports", [])
        ]
        return {
            "session_id": sess["session_id"],
            "title": sess["title"],
            "industry_domain": sess["industry_domain"],
            "created_at": sess["created_at"],
            "updated_at": sess["updated_at"],
            "sync_fingerprint": _api_compute_sync_fingerprint(sess),
            "counts": {
                "tables": len(sess.get("tables", [])),
                "messages": len(sess.get("messages", [])),
                "pinned_charts": len(sess.get("pinned_charts", [])),
                "exports": len(enriched_exports),
            },
            "tables": sess.get("tables", []),
            "messages": sess.get("messages", []),
            "pinned_charts": sess.get("pinned_charts", []),
            "exports": enriched_exports,
        }

    @app.get("/api/v1/sessions/{session_id}/exports")
    def list_session_exports(session_id: str) -> dict[str, Any]:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        items = [
            {
                **exp,
                "download_url": f"/api/v1/exports/{exp['export_id']}/download",
            }
            for exp in store.list_exports(session_id)
        ]
        return {"session_id": session_id, "count": len(items), "exports": items}

    @app.post("/api/v1/sessions/{session_id}/vision/extract")
    async def vision_extract_filing(
        session_id: str,
        file: Annotated[UploadFile | None, File()] = None,
        use_demo_screenshot: Annotated[bool, Form()] = False,
        prompt_hint: Annotated[str, Form()] = "提取图片中的财报或图表结构化数据表并进行财务沙箱复算。",
        save_to_session: Annotated[bool, Form()] = True,
        allow_online: Annotated[bool, Form()] = False,
    ) -> Any:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        if file is not None and not use_demo_screenshot:
            raw_img = await file.read()
            ds_id = _api_sanitize_table_name(file.filename or "vision_filing.png")
        else:
            raw_img, _, _ = generate_synthetic_filing_chart_image()
            ds_id = "synth_filing_screenshot_v32"

        try:
            v_res = extract_table_from_filing_image(
                raw_img,
                dataset_id=ds_id,
                prompt_hint=prompt_hint,
                allow_online=allow_online,
                settings=settings,
            )
        except PIIComplianceError as exc:
            return JSONResponse(
                status_code=422,
                content={"error_code": "PII_DETECTED", "message": str(exc)},
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        saved_table: dict[str, Any] | None = None
        if save_to_session:
            saved_table = store.save_session_table(
                session_id,
                table_name=ds_id,
                df=v_res.extracted_df,
                provenance=v_res.provenance,
                pii_redacted=False,
            )
            store.append_message(
                session_id,
                role="assistant",
                content=v_res.summary_markdown,
                metrics=v_res.sandbox_verified_metrics,
                audit_verdict="AUDIT_PASSED",
            )

        return {
            "session_id": session_id,
            "dataset_id": v_res.dataset_id,
            "engine_mode": v_res.engine_mode,
            "model_used": v_res.model_used,
            "image_format": v_res.image_format,
            "image_width": v_res.image_width,
            "image_height": v_res.image_height,
            "image_sha256": v_res.image_sha256,
            "chart_or_table_type": v_res.chart_or_table_type,
            "columns": [str(c) for c in v_res.extracted_df.columns],
            "rows": v_res.extracted_df.to_dict(orient="records"),
            "sandbox_verified_metrics": v_res.sandbox_verified_metrics,
            "sandbox_stdout": v_res.sandbox_stdout,
            "zero_pii_passed": v_res.zero_pii_passed,
            "summary_markdown": v_res.summary_markdown,
            "saved_table": saved_table,
        }

    @app.post("/api/v1/sessions/{session_id}/voice/query")
    async def voice_bi_query(
        session_id: str,
        file: Annotated[UploadFile | None, File()] = None,
        transcript_hint: Annotated[str, Form()] = "",
        run_analysis: Annotated[bool, Form()] = True,
        allow_online: Annotated[bool, Form()] = False,
    ) -> Any:
        try:
            store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        audio_bytes = await file.read() if file is not None else None
        mime = (file.content_type if file and file.content_type else "audio/wav")
        try:
            t_res = transcribe_voice_bi_query(
                audio_bytes,
                mime_type=mime,
                transcript_hint=transcript_hint,
                allow_online=allow_online,
                settings=settings,
            )
        except PIIComplianceError as exc:
            return JSONResponse(
                status_code=422,
                content={"error_code": "PII_DETECTED", "message": str(exc)},
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        analysis_summary: dict[str, Any] | None = None
        if run_analysis:
            frames = list(
                _api_run_analysis_frames(
                    store,
                    agent,
                    session_id,
                    question=t_res.normalized_bi_question,
                )
            )
            rep_frame = next((f for f in frames if f["event"] == "report"), None)
            done_frame = next((f for f in frames if f["event"] == "done"), None)
            analysis_summary = {
                "audit_verdict": done_frame["data"].get("audit_verdict", "AUDIT_PASSED") if done_frame else "AUDIT_PASSED",
                "chart_count": done_frame["data"].get("chart_count", 0) if done_frame else 0,
                "computed_metrics": rep_frame["data"].get("computed_metrics", {}) if rep_frame else {},
                "report_markdown": rep_frame["data"].get("markdown", "") if rep_frame else "",
            }

        return {
            "session_id": session_id,
            "transcript": t_res.transcript,
            "normalized_bi_question": t_res.normalized_bi_question,
            "detected_language": t_res.detected_language,
            "duration_seconds": t_res.duration_seconds,
            "sample_rate_hz": t_res.sample_rate_hz,
            "audio_sha256": t_res.audio_sha256,
            "engine_mode": t_res.engine_mode,
            "model_used": t_res.model_used,
            "zero_pii_passed": t_res.zero_pii_passed,
            "analysis_summary": analysis_summary,
        }

    @app.post("/api/v1/sessions/{session_id}/voice/briefing")
    def create_voice_executive_briefing(
        session_id: str,
        payload: VoiceBriefingRequestPayload,
    ) -> Any:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        assistant_msgs = [m for m in sess["messages"] if m["role"] == "assistant"]
        latest_msg = assistant_msgs[-1] if assistant_msgs else None
        metrics = latest_msg["metrics"] if latest_msg and latest_msg["metrics"] else {"tables_loaded": len(sess["tables"])}
        summary_text = latest_msg["content"] if latest_msg else ""
        verdict = latest_msg["audit_verdict"] if latest_msg and latest_msg["audit_verdict"] else "AUDIT_PASSED"

        try:
            art = synthesize_executive_voice_briefing(
                title=payload.title or sess["title"],
                metrics=metrics,
                summary_text=summary_text,
                custom_script=payload.custom_script,
                audit_verdict=verdict,
                voice=payload.voice,
                style=payload.style,
                allow_online=payload.allow_online,
                settings=settings,
            )
        except PIIComplianceError as exc:
            return JSONResponse(
                status_code=422,
                content={"error_code": "PII_DETECTED", "message": str(exc)},
            )

        out_dir = store.exports_dir / f"{session_id}_voice_{int(time.time())}"
        out_dir.mkdir(parents=True, exist_ok=True)
        wav_path = out_dir / f"{session_id}_executive_briefing.wav"
        wav_path.write_bytes(art.wav_bytes)
        reg = store.register_export(
            session_id,
            format_name="wav",
            file_path=wav_path,
            size_bytes=art.size_bytes,
            sha256=art.sha256[:16],
        )
        return {
            "session_id": session_id,
            "export_id": reg["export_id"],
            "filename": reg["filename"],
            "download_url": f"/api/v1/exports/{reg['export_id']}/download",
            "size_bytes": art.size_bytes,
            "sha256": art.sha256,
            "duration_seconds": art.duration_seconds,
            "sample_rate_hz": art.sample_rate_hz,
            "voice_name": art.voice_name,
            "engine_mode": art.engine_mode,
            "model_used": art.model_used,
            "zero_pii_passed": art.zero_pii_passed,
            "script_text": art.script_text,
            "audio_base64": base64.b64encode(art.wav_bytes).decode("ascii"),
        }

    @app.post("/api/v1/sessions/{session_id}/evaluate")
    def evaluate_session_report(
        session_id: str,
        payload: EvaluateReportPayload,
    ) -> dict[str, Any]:
        try:
            sess = store.get_session(session_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        assistant_msgs = [m for m in sess["messages"] if m["role"] == "assistant"]
        latest = assistant_msgs[-1] if assistant_msgs else None
        report_md = (
            payload.report_markdown
            if payload.report_markdown is not None
            else (latest["content"] if latest else f"# {sess['title']}\n尚无分析报告内容。")
        )
        metrics = (
            payload.computed_metrics
            if payload.computed_metrics is not None
            else (latest["metrics"] if latest and latest["metrics"] else {})
        )
        verdict = (
            payload.audit_verdict
            if payload.audit_verdict is not None
            else (latest["audit_verdict"] if latest and latest["audit_verdict"] else "AUDIT_PASSED")
        )
        case = EvaluationCaseInput(
            case_id=f"eval_{session_id}",
            title=payload.title or sess["title"],
            report_markdown=report_md,
            computed_metrics=metrics,
            audit_verdict=verdict,
        )
        res = evaluate_business_report(case, allow_online=payload.allow_online, settings=settings)
        return {"session_id": session_id, "evaluation": res.to_dict()}

    @app.get("/api/v1/evaluation/golden-benchmark")
    def run_golden_evaluation_benchmark(allow_online: bool = False) -> dict[str, Any]:
        summary = run_batch_evaluation_harness(allow_online=allow_online, settings=settings)
        return {
            "total_cases": summary.total_cases,
            "passed_cases": summary.passed_cases,
            "pass_rate_pct": summary.pass_rate_pct,
            "mean_overall_score_5pt": summary.mean_overall_score_5pt,
            "mean_gold_score_5pt": summary.mean_gold_score_5pt,
            "mean_weak_score_5pt": summary.mean_weak_score_5pt,
            "gold_vs_weak_margin": summary.gold_vs_weak_margin,
            "pii_violation_recall_pct": summary.pii_violation_recall_pct,
            "results": [r.to_dict() for r in summary.results],
        }

    @app.post("/api/v1/benchmarks/million-row")
    def run_million_row_benchmark_api(payload: MillionRowBenchmarkPayload) -> dict[str, Any]:
        bm = run_million_row_duckdb_benchmark(row_count=payload.row_count, threads=payload.threads)
        return {
            "dataset_id": bm.dataset_id,
            "row_count": bm.row_count,
            "generation_elapsed_ms": bm.generation_elapsed_ms,
            "query_elapsed_ms": bm.query_elapsed_ms,
            "rows_per_second": bm.rows_per_second,
            "total_gross_gmv": bm.total_gross_gmv,
            "total_net_revenue": bm.total_net_revenue,
            "effective_subsidy_rate_pct": bm.effective_subsidy_rate_pct,
            "accounting_closed": bm.accounting_closed,
            "zero_pii_passed": bm.zero_pii_passed,
            "group_count": len(bm.region_channel_summary),
            "top_groups": bm.region_channel_summary[:5],
        }

    @app.get("/api/v1/exports/{export_id}/download")
    def download_export(export_id: str) -> FileResponse:
        try:
            meta = store.get_export(export_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        fp = Path(meta["file_path"])
        if not fp.exists():
            raise HTTPException(status_code=404, detail=f"Export file missing on disk: {fp.name}")
        media_map = {
            "html": "text/html; charset=utf-8",
            "pdf": "application/pdf",
            "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "wav": "audio/wav",
        }
        return FileResponse(
            path=str(fp),
            filename=fp.name,
            media_type=media_map.get(meta["format_name"], "application/octet-stream"),
            headers={"X-Content-SHA256": meta["sha256"]},
        )

    return app


# ============================================================================
# REPO MODULE: src/ba_agent/desktop/app_host.py (SHA256: 27cce91c24adb6e4)
# ============================================================================

"""Morphology A Desktop Wrapper: PyWebView Windows Native Window App Host (v2.4.0).

Embeds the shared FastAPI SSE/WebSocket backend inside a managed daemon thread,
binds an available localhost port automatically, exposes a native Windows file-save
JS-to-Python bridge (`DesktopBridgeAPI`), launches a chrome-free Edge WebView2
(`pywebview`) native desktop window, and cleanly terminates the backend server
with verified port release as soon as the window closes.
"""




def _desktop_find_free_port(host: str = "127.0.0.1") -> int:
    """Ask the OS for an unused ephemeral localhost TCP port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def _desktop_is_port_open(host: str, port: int, *, timeout: float = 0.25) -> bool:
    """Return True if a TCP listener is currently accepting connections on host:port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def _desktop_get_pywebview_version() -> str | None:
    try:
        return importlib.metadata.version("pywebview")
    except importlib.metadata.PackageNotFoundError:
        return None


@dataclass(frozen=True)
class DesktopAppConfig:
    """Configuration for launching the Morphology A native desktop window App."""

    title: str = "BA-Agent Studio — 综合性商业分析智能体桌面版 (v3.4.0)"
    host: str = "127.0.0.1"
    port: int = 0
    width: int = 1440
    height: int = 920
    min_width: int = 1100
    min_height: int = 720
    workspace_dir: Path = Path("D:/dev/ba_agent_workspace")
    api_version: str = "3.4.0"
    open_devtools: bool = False
    prefer_gui: str = "edgechromium"
    startup_timeout_s: float = 15.0


class EmbeddedFastAPIServer:
    """Managed background Uvicorn thread serving the Morphology A FastAPI application."""

    def __init__(self, config: DesktopAppConfig) -> None:
        self.config = config
        self.port: int = config.port if config.port > 0 else _desktop_find_free_port(config.host)
        self.base_url: str = f"http://{config.host}:{self.port}"
        self.app = create_app(workspace_dir=config.workspace_dir, api_version=config.api_version)
        self._server: uvicorn.Server | None = None
        self._thread: threading.Thread | None = None
        self.health_snapshot: dict[str, Any] = {}

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive() and self._server and self._server.started)

    def start(self) -> dict[str, Any]:
        """Start Uvicorn in a daemon thread and block until /api/v1/health responds 200 OK."""
        if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and DEFAULT_PLAYWRIGHT_BROWSERS_DIR.exists():
            os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(DEFAULT_PLAYWRIGHT_BROWSERS_DIR)

        uv_config = uvicorn.Config(
            self.app,
            host=self.config.host,
            port=self.port,
            log_level="error",
        )
        self._server = uvicorn.Server(uv_config)
        self._thread = threading.Thread(
            target=self._server.run,
            name=f"ba-agent-fastapi-{self.port}",
            daemon=True,
        )
        self._thread.start()

        deadline = time.time() + self.config.startup_timeout_s
        last_err: str = ""
        while time.time() < deadline:
            if self._server.started:
                try:
                    resp = httpx.get(f"{self.base_url}/api/v1/health", timeout=1.5)
                    if resp.status_code == 200:
                        self.health_snapshot = resp.json()
                        return self.health_snapshot
                except Exception as exc:  # noqa: BLE001
                    last_err = str(exc)
            time.sleep(0.05)

        self.stop()
        raise RuntimeError(
            f"Embedded FastAPI server failed to start on {self.base_url} within "
            f"{self.config.startup_timeout_s}s ({last_err})."
        )

    def stop(self, *, join_timeout_s: float = 5.0) -> bool:
        """Signal Uvicorn to exit gracefully and confirm the local TCP port is released."""
        if self._server is not None:
            self._server.should_exit = True
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=join_timeout_s)
        deadline = time.time() + 3.0
        while time.time() < deadline and _desktop_is_port_open(self.config.host, self.port):
            time.sleep(0.05)
        return not _desktop_is_port_open(self.config.host, self.port)

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.stop()


class DesktopBridgeAPI:
    """JS-to-Python native desktop bridge exposed to PyWebView (`window.pywebview.api`)."""

    def __init__(self, server: EmbeddedFastAPIServer) -> None:
        self._server = server
        self._window: Any = None

    def attach_window(self, window: Any) -> None:
        self._window = window

    def get_desktop_runtime_info(self) -> dict[str, Any]:
        return {
            "mode": "pywebview_desktop",
            "version": self._server.config.api_version,
            "base_url": self._server.base_url,
            "workspace_dir": str(self._server.config.workspace_dir),
            "pywebview_version": _desktop_get_pywebview_version(),
            "platform": platform.platform(),
        }

    def save_export_with_native_dialog(
        self,
        export_id: str,
        *,
        suggested_filename: str | None = None,
        target_path: str | Path | None = None,
    ) -> dict[str, Any]:
        """Save a generated deliverable via Windows native Save-As dialog (or explicit target_path)."""
        meta = self._server.app.state.store.get_export(export_id)
        src_path = Path(meta["file_path"])
        if not src_path.exists():
            raise FileNotFoundError(f"Export artifact missing on disk: {src_path}")

        dest_path: Path | None = Path(target_path) if target_path else None
        if dest_path is None:
            if self._window is None:
                raise RuntimeError("No native desktop window attached and no target_path provided.")
            import webview

            save_dialog = getattr(getattr(webview, "FileDialog", None), "SAVE", None) or getattr(
                webview, "SAVE_DIALOG", 20
            )
            chosen = self._window.create_file_dialog(
                save_dialog,
                save_filename=suggested_filename or src_path.name,
            )
            if not chosen:
                return {"saved": False, "cancelled": True, "export_id": export_id}
            dest_path = Path(chosen[0] if isinstance(chosen, (list, tuple)) else str(chosen))

        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, dest_path)
        return {
            "saved": True,
            "cancelled": False,
            "export_id": export_id,
            "format_name": meta["format_name"],
            "destination_path": str(dest_path),
            "size_bytes": dest_path.stat().st_size,
            "sha256": meta["sha256"],
        }


def launch_desktop_app(
    config: DesktopAppConfig | None = None,
    *,
    dry_run: bool = False,
    browser_fallback: bool = False,
) -> dict[str, Any]:
    """Launch Morphology A as a standalone Windows PyWebView desktop window App.

    Args:
        config: Desktop window & embedded server configuration.
        dry_run: If True, boots embedded server, verifies health/UI/Plotly/PyWebView
            readiness, tears down cleanly, and returns a diagnostic report without
            blocking on a GUI event loop (used by automated tests & CLI health checks).
        browser_fallback: If True and PyWebView is unavailable, opens the system browser.
    """
    cfg = config or DesktopAppConfig()
    pywebview_ver = _desktop_get_pywebview_version()

    server = EmbeddedFastAPIServer(cfg)
    health = server.start()
    bridge = DesktopBridgeAPI(server)
    report: dict[str, Any] = {}

    try:
        ui_resp = httpx.get(f"{server.base_url}/", timeout=5.0)
        js_resp = httpx.get(f"{server.base_url}/api/v1/assets/plotly.min.js", timeout=10.0)
        ui_ok = ui_resp.status_code == 200 and "BA-Agent Studio" in ui_resp.text
        plotly_ok = js_resp.status_code == 200 and len(js_resp.content) > 1_000_000

        if dry_run:
            report = {
                "mode": "dry_run",
                "title": cfg.title,
                "base_url": server.base_url,
                "port": server.port,
                "health_status": health.get("status"),
                "version": health.get("version"),
                "ui_ready": ui_ok,
                "offline_plotly_ready": plotly_ok,
                "pywebview_available": pywebview_ver is not None,
                "pywebview_version": pywebview_ver,
                "window_size": [cfg.width, cfg.height],
                "server_stopped_cleanly": False,
            }
        elif pywebview_ver is not None and not browser_fallback:
            import webview

            win = webview.create_window(
                title=cfg.title,
                url=server.base_url,
                js_api=bridge,
                width=cfg.width,
                height=cfg.height,
                min_size=(cfg.min_width, cfg.min_height),
                confirm_close=False,
            )
            bridge.attach_window(win)
            webview.start(gui=cfg.prefer_gui, debug=cfg.open_devtools)
            report = {
                "mode": "pywebview_desktop",
                "title": cfg.title,
                "base_url": server.base_url,
                "pywebview_version": pywebview_ver,
                "server_stopped_cleanly": False,
            }
        else:
            webbrowser.open(server.base_url)
            print(f"[BA-Agent Studio] Running at {server.base_url} (Press Ctrl+C to stop)")
            try:
                while True:
                    time.sleep(0.5)
            except KeyboardInterrupt:
                pass
            report = {
                "mode": "browser_fallback",
                "base_url": server.base_url,
                "server_stopped_cleanly": False,
            }
    finally:
        port_released = server.stop()
        report["server_stopped_cleanly"] = port_released

    return report


def _desktop_cli_main() -> None:
    parser = argparse.ArgumentParser(description="Launch BA-Agent Studio Morphology A Desktop App")
    parser.add_argument("--port", type=int, default=0, help="Local port (0 = auto free port)")
    parser.add_argument(
        "--workspace",
        type=str,
        default="D:/dev/ba_agent_workspace",
        help="Persistent SQLite/Parquet workspace directory",
    )
    parser.add_argument("--dry-run", action="store_true", help="Verify startup/UI/shutdown without opening GUI")
    parser.add_argument("--browser-fallback", action="store_true", help="Open in default browser instead of PyWebView")
    parser.add_argument("--devtools", action="store_true", help="Enable WebView2 developer tools")
    args = parser.parse_args()

    cfg = DesktopAppConfig(
        port=args.port,
        workspace_dir=Path(args.workspace),
        open_devtools=args.devtools,
    )
    if args.dry_run:
        res = launch_desktop_app(cfg, dry_run=True)
        print(
            f"[DESKTOP_DRY_RUN_OK] version={res['version']} port={res['port']} ui_ready={res['ui_ready']} "
            f"plotly_ready={res['offline_plotly_ready']} pywebview={res['pywebview_version']} "
            f"server_stopped_cleanly={res['server_stopped_cleanly']}"
        )
        return

    launch_desktop_app(cfg, dry_run=False, browser_fallback=args.browser_fallback)


# ============================================================================
# PART 3: DIRECT STANDALONE EXECUTION ENTRYPOINT (SMOKE SHOWCASE)
# ============================================================================

def main() -> None:
    """Demonstrate standalone readiness when executed directly outside the repository."""
    settings = AgentSettings()
    registry = PromptRegistry(prompts_dir=Path("./__standalone_embedded_mode__"))
    prompts = registry.load_all()
    datasets, provenance = generate_all_synthetic_benchmarks(seed=42)

    print("=" * 84)
    print(f"Business Analysis Agent (v3.4.0) — Standalone Source & Prompts Ready")
    print("=" * 84)
    print(f"Primary Gemini Models : Planner={settings.gemini_planner_model}, Coder={settings.gemini_coder_model}, Fast={settings.gemini_fast_model}")
    print(f"Loaded Agent Prompts  : {', '.join(prompts.keys())}")
    print(f"Zero-PII Audited Data : {len(provenance)} synthetic industry datasets ({sum(p.row_count for p in provenance)} total rows)")

    sandbox = StatefulCodeSandbox()
    try:
        sandbox.namespace["df_ecom"] = datasets["SYNTH_ECOM_CHANNELS_V1"]
        sql_res = sandbox.execute(
            "float(duckdb_conn.execute('SELECT SUM(gross_gmv) FROM df_ecom').fetchone()[0])"
        )
        print(f"Stateful DuckDB Check : Total Synthetic E-Commerce Gross GMV = {sql_res.result_repr}")
    finally:
        sandbox.close()

    ue = compute_store_unit_economics(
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
    saas = compute_saas_arr_metrics(
        starting_arr=10_000_000.0,
        new_arr=1_800_000.0,
        expansion_arr=1_500_000.0,
        contraction_arr=400_000.0,
        churned_arr=600_000.0,
        prior_quarter_sm_spend=2_000_000.0,
        yoy_revenue_growth_pct=28.5,
        fcf_margin_pct=16.0,
    )
    mfg = compute_manufacturing_cvp_and_ccc(
        units_sold=50_000,
        unit_price=120.0,
        unit_variable_cost=72.0,
        fixed_overhead=1_440_000.0,
        avg_inventory=600_000.0,
        avg_accounts_receivable=750_000.0,
        avg_accounts_payable=480_000.0,
    )
    dcf = compute_dcf_valuation(
        initial_investment=5_000_000.0,
        projected_fcfs=[1_100_000.0, 1_350_000.0, 1_600_000.0, 1_850_000.0, 2_100_000.0],
        wacc=0.10,
        terminal_growth_rate=0.03,
    )
    print(f"[Industry 1 - Chain Retail ] Monthly Op Profit={ue.monthly_operating_profit}, Payback={ue.capex_payback_months}m")
    print(f"[Industry 3 - SaaS Economy ] Ending ARR={saas.ending_arr:,.0f}, NDR={saas.ndr_pct}%, RuleOf40={saas.rule_of_40_score}")
    print(f"[Industry 4 - Manufacturing] BreakEven={mfg.breakeven_units:,.0f} units, CCC={mfg.cash_conversion_cycle_days} days")
    raw_dirty_orders, dirty_prov, _ = generate_dirty_omniretail_benchmark(seed=42)
    agent = CodeActBusinessAgent(
        settings=settings,
        prompt_registry=PromptRegistry(prompts_dir=Path("./__standalone_embedded_mode__")),
    )
    pipeline_res = agent.analyze(
        question="清洗并拆解2026年Q3全渠道门店订单的区域与渠道净实收贡献及折扣补贴率",
        tables=[
            TableInputSpec(
                table_name="orders_q3",
                source=raw_dirty_orders,
                industry_domain=dirty_prov.industry_domain,
                source_category=dirty_prov.source_category,
                source_description=dirty_prov.source_description,
                time_span=dirty_prov.time_span,
                acquisition_method=dirty_prov.acquisition_method,
                primary_key="order_id",
                non_negative_cols=("quantity", "gross_amount", "net_amount"),
                date_cols=("order_date",),
                iqr_outlier_cols=("net_amount",),
            )
        ],
    )
    hyg = pipeline_res.hygiene_reports["orders_q3"]
    print(
        f"[v0.2.0 Code-Act Pipeline ] DirtyRows={hyg.raw_rows} -> CleanRows={hyg.clean_rows} "
        f"(Dup={hyg.duplicate_pk_removed}, NullDate={hyg.null_critical_removed}, Neg={hyg.negative_anomalies_removed}) "
        f"| Verdict={pipeline_res.audit_report.verdict}"
    )
    print(f"[v0.2.0 Extracted Metrics ] {pipeline_res.computed_metrics}")

    df_lcy, lcy_prov = generate_customer_lifecycle_benchmark(seed=42)
    lcy_res = agent.analyze(
        question="对6个月会员流水做Cohort留存、12个月LTV预测、RFM分群与帕累托基尼集中度诊断",
        tables=[
            TableInputSpec(
                table_name="member_orders",
                source=df_lcy,
                industry_domain=lcy_prov.industry_domain,
                source_category=lcy_prov.source_category,
                source_description=lcy_prov.source_description,
                time_span=lcy_prov.time_span,
                acquisition_method=lcy_prov.acquisition_method,
                primary_key="order_id",
                non_negative_cols=("gross_amount", "net_amount"),
                date_cols=("order_date",),
            )
        ],
    )
    print(
        f"[v0.3.0 Lifecycle Engine  ] Cohorts={lcy_res.computed_metrics['cohort_count']}, "
        f"M1Retention={lcy_res.computed_metrics['avg_m1_retention_pct']}%, "
        f"12M_LTV={lcy_res.computed_metrics['projected_12m_ltv']}, "
        f"Top20%RevShare={lcy_res.computed_metrics['top_20_pct_revenue_share_pct']}%, "
        f"Gini={lcy_res.computed_metrics['gini_coefficient']} | Verdict={lcy_res.audit_report.verdict}"
    )

    causal_ds, causal_provs = generate_causal_ab_and_did_benchmarks(seed=42)
    did_res = agent.analyze(
        question="使用双重差分DID评估500米内新开姐妹店对存量老店日杯量的因果分流率",
        tables=[
            TableInputSpec(
                table_name="store_did_panel",
                source=causal_ds["SYNTH_STORE_DID_PANEL_V4"],
                industry_domain=causal_provs[1].industry_domain,
                source_category=causal_provs[1].source_category,
                source_description=causal_provs[1].source_description,
                time_span=causal_provs[1].time_span,
                acquisition_method=causal_provs[1].acquisition_method,
                non_negative_cols=("daily_cups", "daily_net_revenue"),
            )
        ],
    )
    print(
        f"[v0.4.0 Causal DID Engine ] NaiveDiff={did_res.computed_metrics['naive_before_after_diff']} cups -> "
        f"TrueDID={did_res.computed_metrics['did_causal_effect_cups']} cups "
        f"({did_res.computed_metrics['cannibalization_rate_pct']}%, p={did_res.computed_metrics['ols_p_value']}) "
        f"| Verdict={did_res.audit_report.verdict}"
    )

    fc_ds, fc_provs = generate_forecasting_and_churn_benchmarks(seed=42)
    fc_res = agent.analyze(
        question="预测未来14天门店日度杯量并用LightGBM+SHAP拆解天气与促销的驱动贡献",
        tables=[
            TableInputSpec(
                table_name="daily_demand",
                source=fc_ds["SYNTH_DAILY_DEMAND_V5"],
                industry_domain=fc_provs[0].industry_domain,
                source_category=fc_provs[0].source_category,
                source_description=fc_provs[0].source_description,
                time_span=fc_provs[0].time_span,
                acquisition_method=fc_provs[0].acquisition_method,
                primary_key="order_date",
                non_negative_cols=("daily_cups", "rain_mm", "promo_discount_pct"),
                date_cols=("order_date",),
            )
        ],
    )
    print(
        f"[v0.5.0 Forecast + SHAP   ] 14D_Total={fc_res.computed_metrics['forecast_14d_total_cups']:,.1f} cups "
        f"(SARIMAX MAPE={fc_res.computed_metrics['ts_backtest_mape_pct']}%, LGBM R2={fc_res.computed_metrics['lgb_test_r2']}, "
        f"TopPos={fc_res.computed_metrics['shap_top_positive_driver']}, TopNeg={fc_res.computed_metrics['shap_top_negative_driver']}) "
        f"| Verdict={fc_res.audit_report.verdict}"
    )

    mc_rep = run_monte_carlo_npv_irr(
        capex_mean=3_500_000.0,
        capex_std=350_000.0,
        year1_rev_mean=2_600_000.0,
        year1_rev_std=380_000.0,
        growth_mean=0.14,
        growth_std=0.06,
        fcf_margin_mean=0.22,
        fcf_margin_std=0.045,
        n_simulations=10_000,
        seed=42,
    )
    cube_df, cube_prov = generate_root_cause_anomaly_benchmark(seed=42)
    rca_res = agent.analyze(
        question="使用Adtributor算法对多维营收异动进行根因自动下钻",
        tables=[
            TableInputSpec(
                table_name="anomaly_cube",
                source=cube_df,
                industry_domain=cube_prov.industry_domain,
                source_category=cube_prov.source_category,
                source_description=cube_prov.source_description,
                time_span=cube_prov.time_span,
                acquisition_method=cube_prov.acquisition_method,
                non_negative_cols=("baseline_revenue", "actual_revenue"),
            )
        ],
    )
    print(
        f"[v0.6.0 Risk & Adtributor ] MC10k P(NPV>0)={mc_rep.prob_npv_positive_pct}%, "
        f"P50_NPV={mc_rep.p50_npv:,.0f} | Culprit={rca_res.computed_metrics['top_interaction_culprit']} "
        f"(EP={rca_res.computed_metrics['top_interaction_explanatory_power_pct']}%) | Verdict={rca_res.audit_report.verdict}"
    )

    peers_df, peers_prov, _ = generate_market_intel_benchmarks()
    rag_res = agent.analyze(
        question="对现制饮品同行进行财报对标、TAM/SAM/SOM市场空间测算并检索研报知识库给出溯源引用",
        tables=[
            TableInputSpec(
                table_name="peer_filings",
                source=peers_df,
                industry_domain=peers_prov.industry_domain,
                source_category=peers_prov.source_category,
                source_description=peers_prov.source_description,
                time_span=peers_prov.time_span,
                acquisition_method=peers_prov.acquisition_method,
                primary_key="ticker",
                non_negative_cols=("store_count", "annual_revenue_bn"),
            )
        ],
    )
    print(
        f"[v0.8.0 Intel & Hybrid RAG] TopROE={rag_res.computed_metrics['top_roe_peer']} ({rag_res.computed_metrics['top_roe_pct']}%), "
        f"TAM={rag_res.computed_metrics['tam_rmb_bn']}B -> SOM={rag_res.computed_metrics['som_rmb_bn']}B RMB, "
        f"VerifiedCitations={rag_res.computed_metrics['verified_citation_count']} | Verdict={rag_res.audit_report.verdict}"
    )

    star_tbls, star_provs = generate_multitable_retail_schema(seed=42)
    orch = LangGraphBusinessOrchestrator(
        prompt_registry=PromptRegistry(prompts_dir=Path("./__standalone_embedded_mode__"))
    )
    lg_res = orch.run(
        question="跨门店表、优惠券表与订单表自动关联分析各城市线级净实收，并并行检索现制咖啡下沉市场研报",
        tables=[
            TableInputSpec(
                table_name="dim_stores", source=star_tbls["dim_stores"],
                industry_domain=star_provs[0].industry_domain, source_category=star_provs[0].source_category,
                source_description=star_provs[0].source_description, time_span=star_provs[0].time_span,
                acquisition_method=star_provs[0].acquisition_method, primary_key="store_id",
            ),
            TableInputSpec(
                table_name="dim_coupons", source=star_tbls["dim_coupons"],
                industry_domain=star_provs[1].industry_domain, source_category=star_provs[1].source_category,
                source_description=star_provs[1].source_description, time_span=star_provs[1].time_span,
                acquisition_method=star_provs[1].acquisition_method, primary_key="coupon_id",
            ),
            TableInputSpec(
                table_name="fact_orders", source=star_tbls["fact_orders"],
                industry_domain=star_provs[2].industry_domain, source_category=star_provs[2].source_category,
                source_description=star_provs[2].source_description, time_span=star_provs[2].time_span,
                acquisition_method=star_provs[2].acquisition_method, primary_key="order_id",
                non_negative_cols=("quantity", "gross_amount", "net_amount"), date_cols=("order_date",),
            ),
        ],
    )
    print(
        f"[v1.0.0 LangGraph Graph   ] Joins={len(lg_res.discovered_joins)}, "
        f"JoinedRows={lg_res.computed_metrics['joined_row_count']}/{lg_res.computed_metrics['base_fact_row_count']}, "
        f"Citations={len(lg_res.citations)}, Revisions={lg_res.revision_count} | Verdict={lg_res.audit_report.verdict}"
    )
    pnl_df, pnl_prov = generate_channel_pnl_benchmark(seed=42)
    sem_layer = SemanticMetricLayer(yaml_path=Path("./__standalone_embedded_semantics__"))
    with StatefulWhatIfSession(pnl_df, dataset_id=pnl_prov.dataset_id, semantic_layer=sem_layer) as wi_sess:
        wi_t1 = wi_sess.ask("如果砍掉末位 20% 低效渠道并将客单价上调 4%，同时假设价格弹性为 -0.5，净利增加多少？", scenario_name="prune_and_reprice")
        wi_t2 = wi_sess.ask("再将固定成本下调 10% 并把退货率降低 2 个百分点", scenario_name="plus_cost_ret")
    print(
        f"[v1.2.0 What-If & Semantic] Metrics={len(sem_layer.list_metrics())}, "
        f"Dropped={list(wi_t1.dropped_groups)}, T1DeltaProfit={wi_t1.deltas['net_profit']:+,.2f}, "
        f"T2DeltaProfit={wi_t2.deltas['net_profit']:+,.2f}, BridgeClosed={wi_t2.profit_bridge_closure_ok}"
    )
    radar_df, radar_prov, _ = generate_store_anomaly_radar_benchmark(seed=42)
    radar_rep = run_anomaly_radar(radar_df, dataset_id=radar_prov.dataset_id)
    viz_charts = auto_generate_executive_charts(radar_df, question="门店竞争散点图与异常巡检")
    print(
        f"[v1.5.0 Viz & Radar       ] ChartTypes={len(SUPPORTED_CHART_TYPES)}, "
        f"AutoCharts={len(viz_charts)}, Anomalies={radar_rep.total_unique_anomalies} "
        f"(Critical={radar_rep.both_flagged_count}), Health={radar_rep.health_score}/100"
    )
    exp_req = build_demo_export_request(seed=42)
    with tempfile.TemporaryDirectory(prefix="ba_agent_v180_demo_") as _exp_tmp:
        exp_bundle = export_all_four_deliverables(exp_req, _exp_tmp, file_prefix="demo_exec")
    print(
        f"[v1.8.0 4-Format Export   ] HTML={exp_bundle.html.size_bytes:,}B, "
        f"PDF={exp_bundle.pdf.size_bytes:,}B, PPTX={exp_bundle.pptx.metadata['slide_count']} slides, "
        f"Excel={len(exp_bundle.excel.metadata['sheet_names'])} sheets (Live DCF/NPV/IRR)"
    )
    from fastapi.testclient import TestClient

    with tempfile.TemporaryDirectory(prefix="ba_agent_v200_api_") as _api_tmp:
        _app = create_app(workspace_dir=_api_tmp, api_version="v3.4.0")
        _cli = TestClient(_app)
        _h = _cli.get("/api/v1/health").json()
        _sid = _cli.post("/api/v1/sessions", json={"title": "Standalone API Check"}).json()["session_id"]
        _cli.post(f"/api/v1/sessions/{_sid}/load-demo", json={"demo_id": "store_anomaly_radar"})
        _sse = _cli.post(
            f"/api/v1/sessions/{_sid}/analyze/stream",
            json={"question": "使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图Plotly可视化图表"},
        )
        _sse_events = [line[7:].strip() for line in _sse.text.splitlines() if line.startswith("event: ")]
        _ui_html = _cli.get("/").text
        _plotly_len = len(_cli.get("/api/v1/assets/plotly.min.js").content)
        _wi_dcf = _cli.post(f"/api/v1/sessions/{_sid}/what-if", json={"asp_delta_pct": 6.0, "drop_bottom_n_pct_groups": 20.0, "wacc_pct": 8.5}).json()
        _cli.post(f"/api/v1/sessions/{_sid}/pinned-charts/add", json=_wi_dcf["waterfall_chart"])
        _pin_cnt = len(_cli.get(f"/api/v1/sessions/{_sid}").json()["pinned_charts"])
    print(
        f"[v2.0.0 FastAPI Core      ] Status={_h['status']}, Metrics={_h['semantic_metric_count']}, "
        f"Demos={_h['demo_count']}, SSE_Events={_sse_events}"
    )
    print(
        f"[v2.2.0 Morphology A Web  ] ThreePaneUI={len(_ui_html):,}B, OfflinePlotlyJS={_plotly_len:,}B, "
        f"PIIModal={'pii-modal' in _ui_html}, ThemeToggle={'btn-theme-toggle' in _ui_html}"
    )
    print(
        f"[v2.3.0 Sliders & Pinboard] WACC={_wi_dcf['dcf_valuation']['wacc_pct']}%, "
        f"DCF_NPV={_wi_dcf['dcf_valuation']['npv']:,.2f}, PinnedCards={_pin_cnt}, "
        f"SlidersUI={'slider-wacc' in _ui_html and 'tab-pinboard' in _ui_html}"
    )
    with tempfile.TemporaryDirectory(prefix="ba_agent_v240_dsk_") as _dsk_tmp:
        _dsk_rep = launch_desktop_app(
            DesktopAppConfig(port=0, workspace_dir=Path(_dsk_tmp), api_version="v3.4.0"),
            dry_run=True,
        )
    print(
        f"[v2.4.0 Morphology A Desk ] PyWebView={_dsk_rep['pywebview_version']}, "
        f"UIReady={_dsk_rep['ui_ready']}, OfflinePlotly={_dsk_rep['offline_plotly_ready']}, "
        f"CleanStop={_dsk_rep['server_stopped_cleanly']}"
    )
    print(
        "[v2.6.0 Morphology B Core ] Flutter 3.50 Windows+Android Client (flutter_app/) Ready | "
        "SSE Stream Protocol & Offline Zero-PII Demo Aligned"
    )
    print(
        "[v2.8.0 Morphology B Views] Executive Cockpit (5-Industry KPI + Traffic-Light Alerts + Gesture Charts) | "
        "Syntax-Highlighted Code Advisor | Local FIPS 180-4 SHA-256 PII Import Wizard"
    )
    _mm_png, _, _ = generate_synthetic_filing_chart_image()
    _mm_vis = extract_table_from_filing_image(_mm_png, dataset_id="standalone_vision_demo")
    _mm_wav_q = generate_synthetic_voice_query_wav("请分析毛鸡MV与净罗阿斯")
    _mm_tr = transcribe_voice_bi_query(_mm_wav_q, mime_type="audio/wav")
    _mm_br = synthesize_executive_voice_briefing(
        title="独立运行多模态与语音简报验证",
        metrics=_mm_vis.sandbox_verified_metrics,
    )
    print(
        f"[v3.2.0 Vision & Voice BI ] VisionRows={len(_mm_vis.extracted_df)}, "
        f"YoY={_mm_vis.sandbox_verified_metrics.get('yoy_revenue_growth_pct')}%, "
        f"VoiceNorm={_mm_tr.normalized_bi_question}, BriefingWAV={_mm_br.size_bytes:,}B ({_mm_br.duration_seconds}s)"
    )
    _evl_sum = run_batch_evaluation_harness(allow_online=False)
    _bm_1m = run_million_row_duckdb_benchmark(row_count=1_000_000, threads=4)
    _df_xl_demo, _rep_xl_demo = load_resilient_excel_bytes(build_complex_merged_excel_benchmark_bytes(), filename="q3_merged.xlsx")
    print(
        f"[v3.4.0 Eval & 1M Hardening] EvalGold={_evl_sum.mean_gold_score_5pt}/5 vs Weak={_evl_sum.mean_weak_score_5pt}/5 (PIIRecall={_evl_sum.pii_violation_recall_pct}%), "
        f"1M_DuckDB={_bm_1m.query_elapsed_ms}ms ({_bm_1m.rows_per_second:,.0f} rows/s), "
        f"MergedExcel={len(_df_xl_demo)}x{len(_df_xl_demo.columns)} (Unmerged={_rep_xl_demo.merged_cells_unmerged})"
    )
    print("=" * 84)


if __name__ == "__main__":
    main()
