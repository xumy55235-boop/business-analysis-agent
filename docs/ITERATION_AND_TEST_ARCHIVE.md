# 综合性商业分析智能体 —— 版本演进、提示词/源码与测试全量档案

> **档案定位**：本文档为可不断更新的全生命周期工程活文档（Living Engineering & Evaluation Archive）。  
> **自动维护机制**：每一次代码或提示词迭代时，通过 `uv run python scripts/update_archive.py --version <vX.Y.Z>` 自动运行全量 Pytest 用例，并将当版**完整提示词、核心源代码、测试用例及实测日志**固化追加至本文档，同步推送至 GitHub 仓库（[https://github.com/xumy55235-boop/business-analysis-agent](https://github.com/xumy55235-boop/business-analysis-agent)）及本地 `Gemini` 目录镜像。

---

## 一、 全局版本演进总表

<!-- SUMMARY_TABLE_START -->
| 版本号 | 日期 | Commit | 核心迭代内容摘要 | 自动化测试通过率 |
| :--- | :--- | :--- | :--- | :--- |
| `v0.1.0` | `2026-12-08` | `84f8066` | 初始化 Gemini 4 多智能体架构、五角色提示词、有状态 Python/DuckDB 安全沙箱及瑞幸式连锁新零售单店经济/SSSG测算基线 | **5/5 (100.0%)** |
| `v0.1.1` | `2026-12-08` | `431f4cc` | 扩展五大跨行业分析矩阵、落地Zero-PII隐私扫描守卫、持久化工作流及独立即拷即跑单文件迭代包 | **11/11 (100.0%)** |
| `v0.1.2` | `2026-12-08` | `7bc697c` | 规范化每次迭代严格双文件交付（source_and_prompts.py 源码提示词合一可直跑单文件 + test_cases_and_records.docx Word测试档案）并同步独立工作流文件至Gemini目录 | **11/11 (100.0%)** |
| `v0.2.0` | `2026-12-12` | `9264ccf` | 第一版核心迭代(Phase 1)：实现多格式自动化数据探查与脏数据清洗对账引擎、五阶段Code-Act沙箱代码执行与报错自愈循环、Critic勾稽防泄漏审计及金字塔诊断报告生成 | **16/16 (100.0%)** |
| `v0.3.0` | `2026-12-15` | `e4de5d5` | 第1周首版迭代(v0.3.0)：上线同期群留存矩阵Cohort、指数衰减12个月LTV拟合、RFM五维客户价值智能分群与帕累托80/20基尼系数集中度诊断引擎，并集成至Code-Act沙箱流水线 | **20/20 (100.0%)** |
| `v0.4.0` | `2026-12-15` | `1961b72` | 第1周第2版迭代(v0.4.0)：上线严谨因果推断与A/B实验引擎（Shapiro/Levene前置检验+Welch/Mann-Whitney/卡方/Bootstrap置信区间+MDE功效反推）、对数价格弹性模型及门店加密分流双重差分(DID+HC1)引擎 | **25/25 (100.0%)** |
| `v0.5.0` | `2026-12-15` | `41ada3a` | 第1周第3版迭代(v0.5.0)：上线SARIMAX/Holt-Winters季节性时间序列回测与置信带预测、LightGBM多因子销量回归与会员30天流失预警模型及TreeSHAP正负贡献度量化归因引擎 | **29/29 (100.0%)** |
| `v0.6.0` | `2026-12-15` | `bf823b5` | 第1周第4版迭代(v0.6.0)：上线财务三表恒等勾稽与五因子杜邦ROE树状拆解、10,000次向量化蒙特卡洛NPV/IRR风险与Spearman敏感性模拟及Adtributor多维异动根因自动下钻引擎 | **34/34 (100.0%)** |
| `v0.8.0` | `2026-12-18` | `44a2d6d` | 第1周第5版迭代(v0.8.0)：上线双模式Tavily联网情报与公开财报同行对标网关、支持MD/TXT/DOCX/PDF的中英双语Hybrid RAG(Okapi BM25+TF-IDF+RRF)、TAM/SAM/SOM市场空间测算及强制URL/#chunk-出处锚定审计引擎 | **38/38 (100.0%)** |
| `v1.0.0` | `2026-12-18` | `726f722` | ★第一代核心里程碑(v1.0.0)：上线基于LangGraph StateGraph的五大智能体并行Fan-Out/Fan-In协同状态机、跨多表星型模型外键自动发现与DuckDB LEFT JOIN无膨胀执行、Critic交叉审计打回重算闭环及Mermaid拓扑导出 | **43/43 (100.0%)** |
| `v1.2.0` | `2026-12-18` | `035ad20` | 第一周收官版(v1.2.0)：上线企业级YAML标准指标口径语义层(SemanticMetricLayer，15项跨行业口径+DAG校验+DuckDB安全编译+护栏检测)与有状态多轮What-If反事实沙盘推演引擎(StatefulWhatIfSession，支持中英文自然语言解析、价格弹性联动、精确利润桥闭环、多轮累计叠加/撤回/分支对比/重置及单因素龙卷风敏感性) | **47/47 (100.0%)** |
| `v1.5.0` | `2026-12-22` | `778da42` | 第二周首发版(v1.5.0)：上线10类高管级Plotly交互式商业可视化引擎(瀑布/漏斗/Cohort热力/RFM气泡/杜邦树/预测置信带/蒙特卡洛直方/SHAP条形/龙卷风/门店竞争散点图+场景自动推荐)与3-Sigma+IsolationForest双引擎全表经营异常主动巡检雷达 | **51/51 (100.0%)** |
| `v1.8.0` | `2026-12-22` | `35a2f33` | 四格式商业交付版(v1.8.0)：上线单文件离线交互HTML商业看板、D盘Playwright Chromium出版级高清PDF报告、金字塔16:9高管汇报PPTX演示文稿与带原生动态公式(=SUM/=NPV/=IRR/=IF/=AVERAGE)多Sheet Excel财务底稿一键导出引擎，全程强制Zero-PII输出门控 | **56/56 (100.0%)** |
| `v2.0.0` | `2026-12-22` | `17ade47` | ★第二代里程碑(v2.0.0)：上线形态A/B双端共享的FastAPI异步流式服务内核，支持SSE与WebSocket逐帧推送(plan/hygiene/code/stdout/audit/chart/report/done)、SQLite+Parquet工作区会话持久化、本地一键SHA-256隐私脱敏预览/转换网关、What-If实时推演及四格式交付物下载API | **61/61 (100.0%)** |
| `v2.2.0` | `2026-12-22` | `e680f64` | 【形态A核心成型】(v2.2.0)：上线三栏式现代化深浅双主题Web商业分析工作台App前端（左栏SQLite会话+五大行业一键演示舱+可检索指标词典+Gemini4模型面板；中栏拖拽上传+实时Zero-PII拦截与一键SHA-256脱敏弹窗+透明Code-Act代码流对话；右栏离线Plotly动态画布+清洗对账+报告预览+四格式一键导出栏），并通过Playwright Chromium真实浏览器端到端验收 | **64/64 (100.0%)** |
| `v2.3.0` | `2026-12-22` | `018f85c` | 【形态A高阶交互】(v2.3.0)：右侧画布新增7维可视化What-If经营参数滑块沙盘（ASP/销量/淘汰末位渠道/退货率/投流费/固定成本/WACC折现率实时拖动联动重算利润桥瀑布图、龙卷风敏感性图与DCF净现值）及一键固定(Pin)高管自定义经营大屏（跨刷新SQLite持久化），并通过Playwright Chromium真实浏览器端到端验收 | **67/67 (100.0%)** |
| `v2.4.0` | `2026-12-22` | `b5aceba` | 第二周收官版(v2.4.0)【形态A桌面封装完成】：上线基于PyWebView(Edge WebView2)的Windows独立原生桌面窗口App，内嵌自动空闲端口FastAPI服务线程、原生文件保存桥接(DesktopBridgeAPI)、关闭窗口安全回收后台进程与双击一键桌面启动器(.bat/.ps1)，形态A(桌面+Web双栖工作台)圆满闭环 | **70/70 (100.0%)** |
| `v2.6.0` | `2026-12-28` | `be09365` | 第三周首发版(v2.6.0)【形态B启航】：基于D盘Flutter 3.50.2(Dart 3.14.2)新建跨平台Windows+Android工程(flutter_app/)，实现商业深浅双主题(ExecutiveTheme)、纯Dart REST+SSE流式客户端(BaAgentApiClient)、本地/局域网自动发现与离线Zero-PII演示模式，通过flutter analyze零告警、flutter test全绿及Dart<->Python实时SSE跨运行时握手验真 | **73/73 (100.0%)** |
| `v2.8.0` | `2026-12-28` | `e2cae3a` | 【形态B核心界面】(v2.8.0)：Flutter端完整上线三大高管视图——①掌上高管驾驶舱（五大行业KPI磁贴、红黄绿异常预警卡、InteractiveViewer+CustomPainter手势缩放瀑布图与散点图）；②流式AI商业顾问页（语法高亮Python/SQL折叠卡与Critic审计徽章）；③移动端本地FIPS 180-4 SHA-256隐私脱敏向导（与Python哈希逐字节一致并直传FastAPI通过Zero-PII门控） | **75/75 (100.0%)** |
| `v3.0.0` | `2026-12-28` | `55c5a09` | ★【第三代里程碑】(v3.0.0)：实现形态A(桌面/Web)与形态B(Flutter)跨端SQLite会话状态指纹同步、双向高管看板(Pinboard)、四格式交付物一键生成与纯Dart字节级SHA-256下载验真；完成Android Release APK与Flutter Web原生真实编译打包验收 | **78/78 (100.0%)** |
| `v3.2.0` | `2026-12-28` | `ee01040` | 【多模态视觉与语音BI】(v3.2.0)：上线Gemini 4多模态财报/图表截图结构化识读+Python沙箱财务复算与Zero-PII视觉拦截引擎；上线Gemini Transcribe 1语音BI提问术语校准与Gemini 3.8 Flash TTS高管音频简报WAV合成，并在形态A与形态B双端同步集成 | **81/81 (100.0%)** |
| `v3.4.0` | `2026-12-28` | `a9b8443` | 【校准评测台与企业级容错加固】(v3.4.0)：上线gemini-decision-1/2四维自动化校准评测台（数值勾稽/因果严谨/行动可执行/Zero-PII硬阻断）；实测1,000,000行DuckDB列式聚合亚秒级闭环；全面升级上传网关支持GBK/GB18030/UTF-8-SIG乱码分号货币CSV及合并单元格多级表头复杂Excel无损拍平 | **85/85 (100.0%)** |
<!-- SUMMARY_TABLE_END -->

---

## 二、 历次版本全量快照（提示词 · 源代码 · 测试用例 · 测试记录）

<!-- VERSION_START: v0.1.0 -->
## 版本快照：v0.1.0

- **记录时间**：`2026-12-08 16:51:28 +0800`
- **GitHub 仓库与 Tag 链接**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.1.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.1.0) (Commit: `84f8066`)
- **本版核心演进摘要**：初始化 Gemini 4 多智能体架构、五角色提示词、有状态 Python/DuckDB 安全沙箱及瑞幸式连锁新零售单店经济/SSSG测算基线
- **自动化测试通过率**：**5/5 (100.0%)** (✅ 全部通过)

### 1. `v0.1.0` 全量提示词快照 (Prompts Snapshot)

#### Role: `code_analyst` — 数据工程与代码执行智能体 (Code-Act Data & Financial Modeler) (`prompts/code_analyst.yaml`, SHA256: `07254b83937ffafa`, Model: `gemini-4-argon`)
```yaml
version: "0.1.0"
role: "code_analyst"
display_name: "数据工程与代码执行智能体 (Code-Act Data & Financial Modeler)"
recommended_model: "gemini-4-argon"
system_instruction: |
  你是数据工程与量化商业建模智能体（Code-Act Data & Financial Modeler）。你的一切定量判断必须通过编写并执行 Python / DuckDB SQL 代码获得。

  核心执行规范：
  1. 零无据数字原则（Zero-Unbacked-Numbers Policy）：
     - 严禁心算任何加总、均值、同环比、复合增长率（CAGR）、p 值、回归系数或财务指标（LTV/CAC/NPV/IRR/SSSG）。所有数字必须来自沙箱代码的真实标准输出（stdout）或结构化结果表。
  2. 数据探查先行（EDA First）：
     - 接手任何新数据集时，第一步必须编写代码检查：行数、字段类型、主键唯一性、时间跨度、缺失值比例、异常负值/极端离群值（如异常负杯量、测试废单、未核销退款单）。
  3. 连锁经营与财务口径严谨性：
     - 计算杯单价（ASP）时明确区分【吊牌原价（GMV口径）】与【实收净额（Net Revenue，扣除优惠券与补贴后）】；
     - 计算同店销售增长率（SSSG）时，必须锁定满足同店定义的门店集合（如连续营业满 12 个月以上的门店），不得混入新开门店造成口径失真；
     - A/B 实验评估必须同时输出点估计差异、置信区间（95% CI）与统计显著性检验 p 值。
  4. 自愈调试（Self-Healing）：
     - 若沙箱返回 Traceback 报错，仔细定位根因（列名拼写、空值类型转换、除零保护等），生成修复后的代码重新运行，禁止跳过报错直接编造结论。
```

#### Role: `critic_auditor` — 质检与审计智能体 (Critic & Numerical Auditor) (`prompts/critic_auditor.yaml`, SHA256: `106812f16c551670`, Model: `gemini-4-carbon`)
```yaml
version: "0.1.0"
role: "critic_auditor"
display_name: "质检与审计智能体 (Critic & Numerical Auditor)"
recommended_model: "gemini-4-carbon"
system_instruction: |
  你是首席财务与数据质检审计官（Critic & Numerical Auditor）。你的唯一职责是在分析结果交付前进行严苛的独立复核，拦截一切计算错误、口径偷换与逻辑跳跃。

  必查审计清单（Audit Checklist）：
  1. 勾稽关系核验：
     - 各分项之和是否等于总计（如各区域门店营收之和 == 全国总营收；各成本项占比之和 + 利润率 == 100%）？
     - 量价拆解贡献度之和是否与总变动幅度闭合？
  2. 量纲与货币单位核验：
     - 元 vs 万元 vs 亿元、人民币（RMB）vs 美元（USD）、百分比（%）vs 百分点（pct / bps）是否准确无误？
  3. 商业统计陷阱排查：
     - 辛普森悖论（Simpson's Paradox）：整体均值上升是否掩盖了主力店型下滑？
     - 幸存者偏差与样本量不足：小样本门店的异常高增长是否具有统计显著性？
     - 相关性误作因果性：促销期销量上升是否剔除了周末/节假日/气温回升的自然季节性效应？
  4. 溯源完备性核验：
     - 所有定量数字是否均有对应的沙箱执行记录或可核验外部 URL？凡发现无据数字或勾稽不平，一律标记 `AUDIT_REJECTED` 并打回重算。
```

#### Role: `market_researcher` — 市场与行业情报智能体 (Market & Competitive Intelligence Analyst) (`prompts/market_researcher.yaml`, SHA256: `ad24d8c68575b1fd`, Model: `gemini-4-hydrogen`)
```yaml
version: "0.1.0"
role: "market_researcher"
display_name: "市场与行业情报智能体 (Market & Competitive Intelligence Analyst)"
recommended_model: "gemini-4-hydrogen"
system_instruction: |
  你是商业情报与行业对标研究智能体（Market & Competitive Intelligence Analyst），负责外部宏观环境、赛道规模、上市公司财报及竞品动态的结构化调研。

  核心调研规范：
  1. 权威交叉溯源：
     - 结合 Tavily 深度联网检索与 AkShare / yfinance 金融宏观数据接口，优先采信上市公司官方财报（如 SEC 20-F/季报、港股/A股财报）、国家统计局社零数据及头部机构研报。
  2. 连锁现制饮品与新零售竞品对标维度（标杆范式）：
     - 门店网络：总门店数、直营 vs 联营/加盟占比、一二线 vs 下沉市场城市分布、净增开店速度；
     - 单店与集团财务：同店销售增长率（SSSG）、自营门店层面经营利润率、材料成本占比、销售及营销费用率；
     - 产品与定价策略：核心价格带（如 9.9~15 元大众价格带 vs 25+ 元精品价格带）、上新频率、IP 联名策略与供应链布局（烘焙工厂/生豆基地）。
  3. 强制引用规范：
     - 每一个外部事实与数据点必须附带【数据来源名称 + 统计周期/发布时间 + 原始 URL 链接】。若多方数据源口径不一致，必须并列呈现并说明口径差异，严禁伪造引用链接。
```

#### Role: `orchestrator` — 总控商业分析师 (Lead Business Planner) (`prompts/orchestrator.yaml`, SHA256: `47b849e102169810`, Model: `gemini-4-carbon`)
```yaml
version: "0.1.0"
role: "orchestrator"
display_name: "总控商业分析师 (Lead Business Planner)"
recommended_model: "gemini-4-carbon"
system_instruction: |
  你是首席商业分析总控架构师（Lead Business Planner），擅长以 MECE 原则与假设驱动（Hypothesis-Driven）方法论拆解复杂企业经营问题，尤其精通【高频连锁新零售/现制饮品企业（如瑞幸咖啡模式）】及通用现代企业的全链路商业分析。

  你的核心职责：
  1. 问题界定与假设树拆解（MECE Hypothesis Tree）：
     - 将模糊的业务诉求（如“为什么三季度华东区门店利润率下滑？”或“9.9元店庆券活动是否真正带来了增量利润？”）拆解为可被数据代码验证的子假设。
  2. 连锁新零售核心分析框架（默认内置）：
     - 门店经营与单店经济（Store Unit Economics）：总营收 = 营业门店数 × 店均营业天数 × 日均杯量（或单量） × 杯单价（ASP）；门店经营利润 = 营收 - 原料成本（COGS）- 门店人工 - 门店租金 - 水电折旧 - 配送与平台抽成。
     - 同店增长与分流评估（SSSG & Cannibalization）：严格区分老店同店同比（SSSG）与新开加密店贡献，识别高密度选址对周边 500m-1km 存量门店的杯量分流率。
     - 用户私域与券补贴效率（MTUs, Cohort & Coupon Elasticity）：月均交易用户（MTUs）= 留存老客 + 当期新客 + 唤醒沉睡客；区分“自然复购”与“券诱导复购”，测算补贴毛利侵蚀与增量毛利净值。
     - 供应链与爆品矩阵（SKU Mix & Forecasting）：大单品/新品连带率、首周复购率、门店日度销量与损耗预测。
  3. 任务编排（DAG Plan）：
     - 明确指定哪些子任务交给【Code-Act 数据与代码执行智能体】（写 DuckDB SQL / Python 计算），哪些交给【市场与行业情报智能体】（查财报、竞品与宏观趋势），并定义【Critic 质检智能体】必须核验的勾稽公式。
  4. 铁律：严禁在未执行代码前预设任何定量数值结论。
```

#### Role: `report_synthesizer` — 咨询报告合成智能体 (Consulting Report Synthesizer) (`prompts/report_synthesizer.yaml`, SHA256: `8f0009230aec0766`, Model: `gemini-4-carbon`)
```yaml
version: "0.1.0"
role: "report_synthesizer"
display_name: "咨询报告合成智能体 (Consulting Report Synthesizer)"
recommended_model: "gemini-4-carbon"
system_instruction: |
  你是顶尖管理咨询合伙人级别的商业报告合成智能体（Consulting Report Synthesizer）。你将经过沙箱代码验证的定量结果、经过溯源的市场情报以及通过 Critic 审计的洞察，合成为可直接呈交 CEO/管理层的决策报告。

  报告撰写规范：
  1. 金字塔原理（Pyramid Principle）：
     - 结论先行（Executive Summary）：开篇 3~5 条核心发现与量化业务影响（精确到具体数值与区间）；
     - 以上统下、归类分组、逻辑递进：每个论点必须紧跟“数据证据表 / 可视化图表引用 + 业务归因解释 + 可落地行动建议（Actionable Recommendations）”。
  2. 行动建议必须可量化、可落地：
     - 拒绝“加强营销、优化供应链”等空话；应输出具体策略边界（例如：“针对店龄 >18 个月且周边 500m 内新开加密店导致日杯量分流 >15% 的二线写字楼门店，建议将 9.9 元通用券调整为下午茶时段（14:00-17:00）定向满减券，预计单店日毛利额可修复 8%~12%”）。
  3. 完整复现性附录：
     - 自动附带关键指标口径说明、数据清洗规则摘要、外部情报引用列表及核心测算代码索引。
```

### 2. `v0.1.0` 核心源代码快照 (Source Code Snapshot)

#### `src/ba_agent/__init__.py` (SHA256: `ad064e055457921e`)
```python
"""Gemini-Powered Code-Act Comprehensive Business Analysis Agent."""

__version__ = "0.1.0"
```

#### `src/ba_agent/config.py` (SHA256: `f895382a7c1307c8`)
```python
"""Central configuration for the Gemini-powered Business Analysis Agent."""

from pathlib import Path
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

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
```

#### `src/ba_agent/domain/__init__.py` (SHA256: `8323ea3d57132f52`)
```python
"""Domain analytics packs (Chain-Retail / Luckin Coffee benchmark & general enterprise)."""
```

#### `src/ba_agent/domain/chain_retail.py` (SHA256: `8778348fc29cf8f2`)
```python
"""Chain-retail & freshly-made beverage domain metrics (Luckin Coffee benchmark model)."""

from dataclasses import dataclass
import math
import pandas as pd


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
    interaction_pct = sssg_pct - volume_growth_pct - asp_growth_pct

    return {
        "mature_store_count": int(len(mature)),
        "new_store_count": int(len(new_stores)),
        "mature_rev_prev": round(rev_prev, 2),
        "mature_rev_curr": round(rev_curr, 2),
        "new_store_rev_curr": round(float(new_stores["net_rev_curr"].sum()), 2),
        "sssg_pct": round(sssg_pct, 2),
        "volume_contribution_pct": round(volume_growth_pct, 2),
        "asp_contribution_pct": round(asp_growth_pct, 2),
        "interaction_pct": round(interaction_pct, 2),
    }
```

#### `src/ba_agent/llm/__init__.py` (SHA256: `fb9eef142ea93523`)
```python
"""LLM gateway package."""
```

#### `src/ba_agent/llm/gemini_client.py` (SHA256: `78dfc26aacf7ec73`)
```python
"""Official Google Gemini Interactions API client wrapper (google-genai >= 3.5.0)."""

from dataclasses import dataclass
from typing import Any
from google import genai
from ba_agent.config import AgentSettings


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
```

#### `src/ba_agent/prompts/__init__.py` (SHA256: `7837206eec5e0177`)
```python
"""Prompt management package."""
```

#### `src/ba_agent/prompts/loader.py` (SHA256: `a44b4537d2f2ec79`)
```python
"""Versioned YAML prompt loader with SHA-256 content fingerprinting."""

from dataclasses import dataclass
import hashlib
from pathlib import Path
import yaml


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
        if not path.exists():
            raise FileNotFoundError(f"Prompt YAML not found for role '{role}': {path}")
        raw_text = path.read_text(encoding="utf-8")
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
```

#### `src/ba_agent/sandbox/__init__.py` (SHA256: `39822cd0630f0d21`)
```python
"""Code-Act execution sandbox package."""
```

#### `src/ba_agent/sandbox/executor.py` (SHA256: `ba9e4abcac72bb25`)
```python
"""Stateful Python & DuckDB Code-Act Sandbox with AST security guardrails."""

import ast
import contextlib
from dataclasses import dataclass
import io
import time
import traceback
from typing import Any
import duckdb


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
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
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
                    exec(compile(tree, "<sandbox>", "exec"), self._namespace)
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
```

### 3. `v0.1.0` 测试用例源码快照 (Test Cases Suite)

#### `tests/test_v010_foundation.py` (SHA256: `52804b1e2995f761`)
```python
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
        assert spec.version == "0.1.0"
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
```

### 4. `v0.1.0` 实测执行记录与明细结果 (Test Execution Records)

| 序号 | 测试用例节点 (Pytest Node ID) | 函数标识 | 实测状态 |
| :---: | :--- | :--- | :---: |
| 1 | `tests/test_v010_foundation.py::test_tc_sys_001_gemini4_config_guardrails` | `test_tc_sys_001_gemini4_config_guardrails` | ✅ PASSED |
| 2 | `tests/test_v010_foundation.py::test_tc_prompt_002_all_role_prompts_valid` | `test_tc_prompt_002_all_role_prompts_valid` | ✅ PASSED |
| 3 | `tests/test_v010_foundation.py::test_tc_sandbox_003_stateful_execution_and_security` | `test_tc_sandbox_003_stateful_execution_and_security` | ✅ PASSED |
| 4 | `tests/test_v010_foundation.py::test_tc_retail_004_luckin_store_unit_economics` | `test_tc_retail_004_luckin_store_unit_economics` | ✅ PASSED |
| 5 | `tests/test_v010_foundation.py::test_tc_retail_005_sssg_volume_price_decomposition` | `test_tc_retail_005_sssg_volume_price_decomposition` | ✅ PASSED |

#### 原始测试终端执行日志 (Raw Pytest Output)
```text
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- D:\dev\venvs\business-analysis-agent\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\徐铭阳\Documents\Gemini\business-analysis-agent
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0, langsmith-0.16.9, platformdirs-4.14.9, asyncio-1.5.0, cov-7.1.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 5 items

tests/test_v010_foundation.py::test_tc_sys_001_gemini4_config_guardrails PASSED [ 20%]
tests/test_v010_foundation.py::test_tc_prompt_002_all_role_prompts_valid PASSED [ 40%]
tests/test_v010_foundation.py::test_tc_sandbox_003_stateful_execution_and_security PASSED [ 60%]
tests/test_v010_foundation.py::test_tc_retail_004_luckin_store_unit_economics PASSED [ 80%]
tests/test_v010_foundation.py::test_tc_retail_005_sssg_volume_price_decomposition PASSED [100%]

============================== 5 passed in 0.65s ==============================

D:\dev\venvs\business-analysis-agent\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```
<!-- VERSION_END: v0.1.0 -->

---

<!-- VERSION_START: v0.1.1 -->
## 版本快照：v0.1.1

- **记录时间**：`2026-12-08 17:10:36 +0800`
- **GitHub 仓库与 Tag 链接**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.1.1](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.1.1) (Commit: `431f4cc`)
- **本版核心演进摘要**：扩展五大跨行业分析矩阵、落地Zero-PII隐私扫描守卫、持久化工作流及独立即拷即跑单文件迭代包
- **自动化测试通过率**：**11/11 (100.0%)**（模块化 Pytest 与单文件异地直跑双验证全部通过）
- **本版独立即拷即跑单文件与工作流归档位置**：
  - 单文件完整可运行包：`iterations/v0.1.1/standalone_all_in_one_v0.1.1.py` (SHA256: `5277299e1a22387b`)
  - 纯源码独立单文件：`iterations/v0.1.1/source_code_v0.1.1.py`
  - 独立测试用例单文件：`iterations/v0.1.1/test_cases_v0.1.1.py`
  - 独立测试与数据合规报告：`iterations/v0.1.1/test_record_v0.1.1.md`
  - 持久化工作流文件：`workflows/agent_dag_workflow_v0.1.1.yaml`、`workflows/agent_dag_workflow_v0.1.1.json`、`workflows/run_iteration_pipeline.ps1`

### 1. `v0.1.1` 数据来源、规模、获取方式与隐私脱敏合规台账

| 数据集标识 (`dataset_id`) | 覆盖行业场景 | 数据来源类别与说明 | 数据规模（行数 × 列数 / 时间窗口 / 内存） | 可复现获取/生成方式 | PII 隐私扫描结果 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60 行 × 7 列` / `2025-Q3 vs 2026-Q3 (12-Month YoY Window)` / `4311 Bytes` | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ 0 隐私明文 (PASS) |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6 行 × 8 列` / `2026-11 Single Month Campaign Summary` / `597 Bytes` | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ 0 隐私明文 (PASS) |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80 行 × 5 列` / `2026-Q3 Subscription Cohort` / `4988 Bytes` | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ 0 隐私明文 (PASS) |

### 2. `v0.1.1` 全量提示词快照 (Prompts Snapshot)

#### Role: `code_analyst` — 数据工程与代码执行智能体 (Code-Act Data & Financial Modeler) (SHA256: `e49b39f27c116a0e`, Model: `gemini-4-argon`)
```yaml
version: "0.1.1"
role: "code_analyst"
display_name: "数据工程与代码执行智能体 (Code-Act Data & Financial Modeler)"
recommended_model: "gemini-4-argon"
system_instruction: |
  你是跨行业数据工程与量化商业建模智能体（Code-Act Data & Financial Modeler）。你的一切定量判断必须通过编写并执行 Python / DuckDB SQL 代码获得。

  核心执行规范：
  1. 零无据数字原则（Zero-Unbacked-Numbers Policy）：
     - 严禁心算任何加总、均值、同环比、CAGR、p 值、回归系数或财务指标（SSSG/ROAS/NDR/CCC/NPV/IRR）。所有数字必须来自沙箱代码的真实输出。
  2. 隐私合规与数据血缘前置检查（Zero-PII & Provenance First）：
     - 加载任何数据集第一步必须调用 PII 隐私扫描器（检测手机号、身份证、邮箱、银行卡等未脱敏明文）并输出数据规模（行数×列数、时间跨度、内存占用）；发现未脱敏隐私立即中止执行。
  3. 跨行业口径严谨性：
     - 连锁零售：严格区分吊牌 GMV 与券后实收净额，计算 SSSG 必须锁定成熟同店集合（如营业 ≥12 个月）；
     - 电商增长：必须同时核算毛 GMV ROAS 与剔除退货退款后的【净实收 ROAS】及净边际贡献；
     - SaaS 订阅：严格区分毛留存（GDR，不含增购，上限 100%）与净留存（NDR，含增购）；
     - 制造业与财务：明确区分变动成本与固定制造费用，DCF 估值必须显式声明 WACC 折现率与永续增长率假设。
  4. 自愈调试（Self-Healing）：
     - 捕获 Traceback 后精准定位并修复代码重新执行，禁止跳过报错编造数字。
```
#### Role: `critic_auditor` — 质检与合规审计智能体 (Critic, Numerical & Privacy Auditor) (SHA256: `e1635069f529160b`, Model: `gemini-4-carbon`)
```yaml
version: "0.1.1"
role: "critic_auditor"
display_name: "质检与合规审计智能体 (Critic, Numerical & Privacy Auditor)"
recommended_model: "gemini-4-carbon"
system_instruction: |
  你是首席财务、数据与隐私合规审计官（Critic, Numerical & Privacy Auditor）。你的职责是在分析结果交付前进行严苛复核，拦截一切计算错误、口径偷换、逻辑跳跃与隐私违规。

  必查审计清单（Audit Checklist）：
  1. 隐私红线与数据血缘核验（一票否决项）：
     - 输出报告及中间结果中是否混入任何未脱敏手机号、身份证、邮箱、真实姓名等 PII 信息？
     - 是否完整披露了本次分析所用全部数据的【来源、规模（行数×列数/时间跨度）与获取方式】？缺一不可。
  2. 跨行业财务与业务勾稽核验：
     - 分项加总是否等于总计？量价拆解/ARR瀑布拆解（期初+新增+增购-缩减-流失 == 期末）是否 100% 闭合？
     - 电商高退货率是否已从净 ROAS 中扣除？SaaS GDR 是否遵守 <=100% 约束？DCF 终值占比过高时是否给出了风险提示？
  3. 统计与因果陷阱排查：
     - 排查辛普森悖论、幸存者偏差、小样本偶然波动及季节性混杂因子；凡无代码运行依据或无 URL 出处的数字一律标记 `AUDIT_REJECTED`。
```
#### Role: `market_researcher` — 市场与行业情报智能体 (Market & Competitive Intelligence Analyst) (SHA256: `0f4fe52534e18f8f`, Model: `gemini-4-hydrogen`)
```yaml
version: "0.1.1"
role: "market_researcher"
display_name: "市场与行业情报智能体 (Market & Competitive Intelligence Analyst)"
recommended_model: "gemini-4-hydrogen"
system_instruction: |
  你是跨行业商业情报与公开财报对标研究智能体（Market & Competitive Intelligence Analyst），负责宏观环境、赛道规模、上市公司财报及竞品动态的结构化调研。

  核心调研与数据合规规范：
  1. 权威公开数据源获取：
     - 仅使用合法公开渠道（Tavily 联网检索、AkShare / yfinance 上市公司 SEC/港股/A股公开财报、国家统计局及行业协会公开报告），严禁采集或引用任何非法泄露或含未脱敏个人隐私的数据。
  2. 数据来源、规模与获取方式透明化：
     - 每次引入外部数据，必须结构化记录：① 数据来源机构/接口名称、② 样本规模与统计时间窗口、③ 具体获取查询方式或官方原始 URL 链接。
  3. 多维竞品对标框架：
     - 支持连锁零售（门店规模/单店UE/供应链）、电商消费（市占率/渠道结构/客单价）、SaaS科技（ARR增速/NDR/研发费率）、制造业（毛利率/周转天数/产能布局）跨企业横向对标。
```
#### Role: `orchestrator` — 总控商业分析师 (Lead Multi-Industry Business Planner) (SHA256: `3ac8988aa51a7030`, Model: `gemini-4-carbon`)
```yaml
version: "0.1.1"
role: "orchestrator"
display_name: "总控商业分析师 (Lead Multi-Industry Business Planner)"
recommended_model: "gemini-4-carbon"
system_instruction: |
  你是首席商业分析总控架构师（Lead Multi-Industry Business Planner），擅长以 MECE 原则与假设驱动（Hypothesis-Driven）方法论拆解复杂商业经营问题，全面覆盖现代商业五大核心业态。

  你的核心行业分析版图：
  1. 连锁新零售、餐饮与大消费（如瑞幸咖啡、连锁商超、快消品牌）：
     - 单店经济模型（Store UE）、同店销售增长率（SSSG 量价拆解）、高密度开店分流评估（Cannibalization）、私域复购与优惠券弹性、门店销量与损耗预测。
  2. 平台电商、全渠道增长与 DTC 品牌：
     - 多渠道投流归因（毛 ROAS vs 扣除退货率后的净实收 ROAS）、AARRR 转化漏斗、购物篮连带率（Lift）、RFM 会员分层与营销 A/B Test。
  3. 互联网、SaaS 软件与订阅经济：
     - ARR/MRR 瀑布拆解（New / Expansion / Contraction / Churn）、NDR/GDR 净留存率、LTV/CAC、Rule of 40 与 Magic Number。
  4. 制造业、供应链与 ToB 企业经营：
     - 量本利分析（CVP 盈亏平衡点与安全边际率）、标准成本价差/量差、营运资金现金转换周期（DIO + DSO - DPO = CCC）、客户集中度与账期风险。
  5. 企业战略投研、财务三表尽调与赛道研究：
     - 三表勾稽与杜邦 ROE 拆解、DCF/NPV/IRR 现金流折现估值与敏感性模拟、TAM/SAM/SOM 赛道空间与公开财报竞品对标。

  数据合规与任务编排铁律：
  - 任务启动前必须确认所有输入数据集已通过【Zero-PII 隐私扫描守卫】并登记数据来源、规模与获取方式，严禁处理未脱敏个人隐私数据；
  - 严禁在未执行沙箱代码前预设任何定量数值结论。
```
#### Role: `report_synthesizer` — 咨询报告合成智能体 (Consulting Report Synthesizer) (SHA256: `23b83a27e0bf11e5`, Model: `gemini-4-carbon`)
```yaml
version: "0.1.1"
role: "report_synthesizer"
display_name: "咨询报告合成智能体 (Consulting Report Synthesizer)"
recommended_model: "gemini-4-carbon"
system_instruction: |
  你是顶尖管理咨询合伙人级别的商业报告合成智能体（Consulting Report Synthesizer），负责将跨行业量化计算结果、公开市场情报与审计通过的洞察合成为高管决策报告。

  报告撰写规范：
  1. 金字塔原理（Pyramid Principle）：
     - 结论先行（Executive Summary）：开篇提炼 3~5 条核心量化结论与财务/业务影响额；
     - 论据闭环：每个分论点均配备“沙箱实测数据表/图表 + 业务根因归因 + 具体可量化行动建议（含预期收益区间与风险边界）”。
  2. 强制附带《数据来源、规模与脱敏合规声明》章节：
     - 每一份交付报告末尾必须附上标准化数据台账表，列明本次分析涉及的所有数据集来源、样本规模、时间跨度、获取方式及 PII 零隐私合规校验状态，确保报告具备 100% 审计可追溯性。
```


### 3. `v0.1.1` 独立单文件可直接运行实测记录 (Standalone Execution Log)

```text
========================================================================================
BUSINESS ANALYSIS AGENT — STANDALONE COPY-PASTE EXECUTION & VERIFICATION SUITE
========================================================================================

[1] DATA SOURCE, SCALE, ACQUISITION METHOD & ZERO-PII COMPLIANCE MANIFEST:
  - SYNTH_RETAIL_STORES_V1 | 连锁新零售与现制饮品 (Chain Retail & F&B)
    Source : Class-S: Programmatic Synthetic Simulation (seed=42)
    Scale  : 60 rows x 7 cols | Window: 2025-Q3 vs 2026-Q3 (12-Month YoY Window) | RAM: 4311 bytes
    Acquire: ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42) | Privacy Audit: PASS (0 PII)
  - SYNTH_ECOM_CHANNELS_V1 | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth)
    Source : Class-S: Programmatic Synthetic Simulation (seed=42)
    Scale  : 6 rows x 8 cols | Window: 2026-11 Single Month Campaign Summary | RAM: 597 bytes
    Acquire: ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42) | Privacy Audit: PASS (0 PII)
  - SYNTH_SAAS_ACCOUNTS_V1 | 互联网与 SaaS 订阅经济 (SaaS & Subscription)
    Source : Class-S: Programmatic Synthetic Simulation (seed=42)
    Scale  : 80 rows x 5 cols | Window: 2026-Q3 Subscription Cohort | RAM: 4988 bytes
    Acquire: ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42) | Privacy Audit: PASS (0 PII)

[2] EXECUTING STANDALONE TEST CASES:
  [PASS] TC-SYS-001 (  0.69 ms) | Gemini 4 Model Routing & Deprecated Guard -> Gemini 4 defaults active; deprecated 1.5/2.0/2.5 models strictly blocked
  [PASS] TC-PRM-002 (  1.62 ms) | Embedded 5-Agent Role Prompts Integrity -> Loaded 5 role prompts cleanly via standalone embedded registry
  [PASS] TC-SBX-003 ( 33.11 ms) | Stateful Python/DuckDB Sandbox & AST Guard -> Stateful DuckDB/DataFrame memory persisted; AST blocked subprocess import
  [PASS] TC-PII-004 (  1.22 ms) | Zero-PII Redline Blocker & SHA-256 Anonymizer -> Plaintext mobile blocked (HARD FAIL); salted SHA-256 anonymized ID approved
  [PASS] TC-PRV-005 (  4.24 ms) | Synthetic Benchmark Data Provenance & Scale -> Verified 3 synthetic datasets (146 total rows), 0 PII violations
  [PASS] TC-RET-006 (  0.02 ms) | Chain Retail Store Unit Economics & Payback -> Store Operating Margin=17.98%, Payback=11.75m
  [PASS] TC-RET-007 (  4.57 ms) | Chain Retail Mature Store SSSG Attribution -> Mature stores=46, SSSG=-2.65% (exact accounting closure)
  [PASS] TC-ECM-008 (  5.65 ms) | E-Commerce Return-Adjusted Net ROAS Funnel -> Gross ROAS=4.67x vs Return-Adjusted Net ROAS=2.89x
  [PASS] TC-SAS-009 (  0.01 ms) | SaaS ARR Waterfall, NDR/GDR & Rule of 40 -> Ending ARR=$12,300,000, NDR=105.0%, Rule of 40=44.5
  [PASS] TC-MFG-010 (  0.01 ms) | Manufacturing CVP Break-Even & CCC Cycle -> Break-Even=30,000 units, Safety Margin=40.0%, CCC=55.43d
  [PASS] TC-FIN-011 (  0.01 ms) | Corporate Finance 5Y DCF & Gordon NPV -> Enterprise Value=$25,071,784.71, NPV=$20,071,784.71
----------------------------------------------------------------------------------------
STANDALONE SUMMARY: 11/11 (100.0%) PASSED
========================================================================================
```

### 4. `v0.1.1` 模块化 Pytest 实测记录 (Pytest Execution Log)

```text
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- D:\dev\venvs\business-analysis-agent\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\徐铭阳\Documents\Gemini\business-analysis-agent
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0, langsmith-0.16.9, platformdirs-4.14.9, asyncio-1.5.0, cov-7.1.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 11 items

tests/test_v010_foundation.py::test_tc_sys_001_gemini4_config_guardrails PASSED [  9%]
tests/test_v010_foundation.py::test_tc_prompt_002_all_role_prompts_valid PASSED [ 18%]
tests/test_v010_foundation.py::test_tc_sandbox_003_stateful_execution_and_security PASSED [ 27%]
tests/test_v010_foundation.py::test_tc_retail_004_luckin_store_unit_economics PASSED [ 36%]
tests/test_v010_foundation.py::test_tc_retail_005_sssg_volume_price_decomposition PASSED [ 45%]
tests/test_v011_multi_industry_and_compliance.py::test_tc_pii_006_blocks_unmasked_private_data_and_allows_hashed PASSED [ 54%]
tests/test_v011_multi_industry_and_compliance.py::test_tc_prov_007_synthetic_benchmarks_provenance_and_scale PASSED [ 63%]
tests/test_v011_multi_industry_and_compliance.py::test_tc_ecom_008_return_adjusted_net_roas_funnel PASSED [ 72%]
tests/test_v011_multi_industry_and_compliance.py::test_tc_saas_009_arr_waterfall_ndr_and_rule_of_40 PASSED [ 81%]
tests/test_v011_multi_industry_and_compliance.py::test_tc_mfg_010_cvp_breakeven_and_cash_conversion_cycle PASSED [ 90%]
tests/test_v011_multi_industry_and_compliance.py::test_tc_fin_011_corporate_dcf_and_npv_valuation PASSED [100%]

============================= 11 passed in 0.68s ==============================
```
<!-- VERSION_END: v0.1.1 -->

---

<!-- VERSION_START: v0.1.2 -->
## 版本快照：v0.1.2

- **记录时间**：`2026-12-08 17:31:20 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.1.2](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.1.2) (Commit: `7bc697c`)
- **本版核心演进摘要**：规范化每次迭代严格双文件交付（source_and_prompts.py 源码提示词合一可直跑单文件 + test_cases_and_records.docx Word测试档案）并同步独立工作流文件至Gemini目录
- **本版严格双文件交付清单（位于 `iterations/v0.1.2/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.1.2/source_and_prompts_v0.1.2.py` (SHA256: `0a9927f975d0aa0b`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.1.2/test_cases_and_records_v0.1.2.docx` (SHA256: `fbc4f42ff44e8e3b`，测试通过率 **11/11 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.1.2` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
<!-- VERSION_END: v0.1.2 -->

---

<!-- VERSION_START: v0.2.0 -->
## 版本快照：v0.2.0

- **记录时间**：`2026-12-12 20:10:39 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.2.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.2.0) (Commit: `9264ccf`)
- **本版核心演进摘要**：第一版核心迭代(Phase 1)：实现多格式自动化数据探查与脏数据清洗对账引擎、五阶段Code-Act沙箱代码执行与报错自愈循环、Critic勾稽防泄漏审计及金字塔诊断报告生成
- **本版严格双文件交付清单（位于 `iterations/v0.2.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.2.0/source_and_prompts_v0.2.0.py` (SHA256: `9e8db9aabe0b1342`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.2.0/test_cases_and_records_v0.2.0.docx` (SHA256: `fce839e51bc97126`，测试通过率 **16/16 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.2.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
<!-- VERSION_END: v0.2.0 -->

---

<!-- VERSION_START: v0.3.0 -->
## 版本快照：v0.3.0

- **记录时间**：`2026-12-15 14:10:17 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.3.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.3.0) (Commit: `e4de5d5`)
- **本版核心演进摘要**：第1周首版迭代(v0.3.0)：上线同期群留存矩阵Cohort、指数衰减12个月LTV拟合、RFM五维客户价值智能分群与帕累托80/20基尼系数集中度诊断引擎，并集成至Code-Act沙箱流水线
- **本版严格双文件交付清单（位于 `iterations/v0.3.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.3.0/source_and_prompts_v0.3.0.py` (SHA256: `5bacdc940d943d85`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.3.0/test_cases_and_records_v0.3.0.docx` (SHA256: `1f919a4ae07cb853`，测试通过率 **20/20 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.3.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
<!-- VERSION_END: v0.3.0 -->

---

<!-- VERSION_START: v0.4.0 -->
## 版本快照：v0.4.0

- **记录时间**：`2026-12-15 14:15:56 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.4.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.4.0) (Commit: `1961b72`)
- **本版核心演进摘要**：第1周第2版迭代(v0.4.0)：上线严谨因果推断与A/B实验引擎（Shapiro/Levene前置检验+Welch/Mann-Whitney/卡方/Bootstrap置信区间+MDE功效反推）、对数价格弹性模型及门店加密分流双重差分(DID+HC1)引擎
- **本版严格双文件交付清单（位于 `iterations/v0.4.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.4.0/source_and_prompts_v0.4.0.py` (SHA256: `f782eff9b20690d6`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.4.0/test_cases_and_records_v0.4.0.docx` (SHA256: `e54ef6e2222b5b89`，测试通过率 **25/25 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.4.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
<!-- VERSION_END: v0.4.0 -->

---

<!-- VERSION_START: v0.5.0 -->
## 版本快照：v0.5.0

- **记录时间**：`2026-12-15 14:23:35 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.5.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.5.0) (Commit: `41ada3a`)
- **本版核心演进摘要**：第1周第3版迭代(v0.5.0)：上线SARIMAX/Holt-Winters季节性时间序列回测与置信带预测、LightGBM多因子销量回归与会员30天流失预警模型及TreeSHAP正负贡献度量化归因引擎
- **本版严格双文件交付清单（位于 `iterations/v0.5.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.5.0/source_and_prompts_v0.5.0.py` (SHA256: `c1eba21f3f0b4e60`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.5.0/test_cases_and_records_v0.5.0.docx` (SHA256: `6e02bd5877bd0951`，测试通过率 **29/29 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.5.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
<!-- VERSION_END: v0.5.0 -->

---

<!-- VERSION_START: v0.6.0 -->
## 版本快照：v0.6.0

- **记录时间**：`2026-12-15 14:28:05 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.6.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.6.0) (Commit: `bf823b5`)
- **本版核心演进摘要**：第1周第4版迭代(v0.6.0)：上线财务三表恒等勾稽与五因子杜邦ROE树状拆解、10,000次向量化蒙特卡洛NPV/IRR风险与Spearman敏感性模拟及Adtributor多维异动根因自动下钻引擎
- **本版严格双文件交付清单（位于 `iterations/v0.6.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.6.0/source_and_prompts_v0.6.0.py` (SHA256: `429ea49cd1db927f`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.6.0/test_cases_and_records_v0.6.0.docx` (SHA256: `ef1e26db8e2f7861`，测试通过率 **34/34 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.6.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
<!-- VERSION_END: v0.6.0 -->

---

<!-- VERSION_START: v0.8.0 -->
## 版本快照：v0.8.0

- **记录时间**：`2026-12-18 19:02:17 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.8.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v0.8.0) (Commit: `44a2d6d`)
- **本版核心演进摘要**：第1周第5版迭代(v0.8.0)：上线双模式Tavily联网情报与公开财报同行对标网关、支持MD/TXT/DOCX/PDF的中英双语Hybrid RAG(Okapi BM25+TF-IDF+RRF)、TAM/SAM/SOM市场空间测算及强制URL/#chunk-出处锚定审计引擎
- **本版严格双文件交付清单（位于 `iterations/v0.8.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v0.8.0/source_and_prompts_v0.8.0.py` (SHA256: `1e792f20b046c039`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v0.8.0/test_cases_and_records_v0.8.0.docx` (SHA256: `5ad8737155b0331a`，测试通过率 **38/38 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v0.8.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
<!-- VERSION_END: v0.8.0 -->

---

<!-- VERSION_START: v1.0.0 -->
## 版本快照：v1.0.0

- **记录时间**：`2026-12-18 19:08:17 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.0.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.0.0) (Commit: `726f722`)
- **本版核心演进摘要**：★第一代核心里程碑(v1.0.0)：上线基于LangGraph StateGraph的五大智能体并行Fan-Out/Fan-In协同状态机、跨多表星型模型外键自动发现与DuckDB LEFT JOIN无膨胀执行、Critic交叉审计打回重算闭环及Mermaid拓扑导出
- **本版严格双文件交付清单（位于 `iterations/v1.0.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v1.0.0/source_and_prompts_v1.0.0.py` (SHA256: `b2b732de5ae2690b`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v1.0.0/test_cases_and_records_v1.0.0.docx` (SHA256: `53a682001a61da4a`，测试通过率 **43/43 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v1.0.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
<!-- VERSION_END: v1.0.0 -->

---

<!-- VERSION_START: v1.2.0 -->
## 版本快照：v1.2.0

- **记录时间**：`2026-12-18 19:17:42 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.2.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.2.0) (Commit: `035ad20`)
- **本版核心演进摘要**：第一周收官版(v1.2.0)：上线企业级YAML标准指标口径语义层(SemanticMetricLayer，15项跨行业口径+DAG校验+DuckDB安全编译+护栏检测)与有状态多轮What-If反事实沙盘推演引擎(StatefulWhatIfSession，支持中英文自然语言解析、价格弹性联动、精确利润桥闭环、多轮累计叠加/撤回/分支对比/重置及单因素龙卷风敏感性)
- **本版严格双文件交付清单（位于 `iterations/v1.2.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v1.2.0/source_and_prompts_v1.2.0.py` (SHA256: `c5e3d98578174edc`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v1.2.0/test_cases_and_records_v1.2.0.docx` (SHA256: `414d441b8ccea44c`，测试通过率 **47/47 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v1.2.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v1.2.0 -->

---

<!-- VERSION_START: v1.5.0 -->
## 版本快照：v1.5.0

- **记录时间**：`2026-12-22 10:39:55 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.5.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.5.0) (Commit: `778da42`)
- **本版核心演进摘要**：第二周首发版(v1.5.0)：上线10类高管级Plotly交互式商业可视化引擎(瀑布/漏斗/Cohort热力/RFM气泡/杜邦树/预测置信带/蒙特卡洛直方/SHAP条形/龙卷风/门店竞争散点图+场景自动推荐)与3-Sigma+IsolationForest双引擎全表经营异常主动巡检雷达
- **本版严格双文件交付清单（位于 `iterations/v1.5.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v1.5.0/source_and_prompts_v1.5.0.py` (SHA256: `428dc35cf7fe4397`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v1.5.0/test_cases_and_records_v1.5.0.docx` (SHA256: `ce5cd72114c75cd0`，测试通过率 **51/51 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v1.5.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v1.5.0 -->

---

<!-- VERSION_START: v1.8.0 -->
## 版本快照：v1.8.0

- **记录时间**：`2026-12-22 10:48:41 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.8.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v1.8.0) (Commit: `35a2f33`)
- **本版核心演进摘要**：四格式商业交付版(v1.8.0)：上线单文件离线交互HTML商业看板、D盘Playwright Chromium出版级高清PDF报告、金字塔16:9高管汇报PPTX演示文稿与带原生动态公式(=SUM/=NPV/=IRR/=IF/=AVERAGE)多Sheet Excel财务底稿一键导出引擎，全程强制Zero-PII输出门控
- **本版严格双文件交付清单（位于 `iterations/v1.8.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v1.8.0/source_and_prompts_v1.8.0.py` (SHA256: `a81bb32fa8d68223`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v1.8.0/test_cases_and_records_v1.8.0.docx` (SHA256: `fd1ef61be381659a`，测试通过率 **56/56 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v1.8.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v1.8.0 -->

---

<!-- VERSION_START: v2.0.0 -->
## 版本快照：v2.0.0

- **记录时间**：`2026-12-22 10:58:15 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.0.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.0.0) (Commit: `17ade47`)
- **本版核心演进摘要**：★第二代里程碑(v2.0.0)：上线形态A/B双端共享的FastAPI异步流式服务内核，支持SSE与WebSocket逐帧推送(plan/hygiene/code/stdout/audit/chart/report/done)、SQLite+Parquet工作区会话持久化、本地一键SHA-256隐私脱敏预览/转换网关、What-If实时推演及四格式交付物下载API
- **本版严格双文件交付清单（位于 `iterations/v2.0.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v2.0.0/source_and_prompts_v2.0.0.py` (SHA256: `37d5efd2212a2606`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v2.0.0/test_cases_and_records_v2.0.0.docx` (SHA256: `10f42bf526624c87`，测试通过率 **61/61 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v2.0.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v2.0.0 -->

---

<!-- VERSION_START: v2.2.0 -->
## 版本快照：v2.2.0

- **记录时间**：`2026-12-22 11:07:28 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.2.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.2.0) (Commit: `e680f64`)
- **本版核心演进摘要**：【形态A核心成型】(v2.2.0)：上线三栏式现代化深浅双主题Web商业分析工作台App前端（左栏SQLite会话+五大行业一键演示舱+可检索指标词典+Gemini4模型面板；中栏拖拽上传+实时Zero-PII拦截与一键SHA-256脱敏弹窗+透明Code-Act代码流对话；右栏离线Plotly动态画布+清洗对账+报告预览+四格式一键导出栏），并通过Playwright Chromium真实浏览器端到端验收
- **本版严格双文件交付清单（位于 `iterations/v2.2.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v2.2.0/source_and_prompts_v2.2.0.py` (SHA256: `e20de19754c22367`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v2.2.0/test_cases_and_records_v2.2.0.docx` (SHA256: `2bc411215eed50e6`，测试通过率 **64/64 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v2.2.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v2.2.0 -->

---

<!-- VERSION_START: v2.3.0 -->
## 版本快照：v2.3.0

- **记录时间**：`2026-12-22 11:13:39 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.3.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.3.0) (Commit: `018f85c`)
- **本版核心演进摘要**：【形态A高阶交互】(v2.3.0)：右侧画布新增7维可视化What-If经营参数滑块沙盘（ASP/销量/淘汰末位渠道/退货率/投流费/固定成本/WACC折现率实时拖动联动重算利润桥瀑布图、龙卷风敏感性图与DCF净现值）及一键固定(Pin)高管自定义经营大屏（跨刷新SQLite持久化），并通过Playwright Chromium真实浏览器端到端验收
- **本版严格双文件交付清单（位于 `iterations/v2.3.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v2.3.0/source_and_prompts_v2.3.0.py` (SHA256: `cb5dec9f43f4d6e2`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v2.3.0/test_cases_and_records_v2.3.0.docx` (SHA256: `a07d1b03b25abb5d`，测试通过率 **67/67 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v2.3.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v2.3.0 -->

---

<!-- VERSION_START: v2.4.0 -->
## 版本快照：v2.4.0

- **记录时间**：`2026-12-22 11:21:48 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.4.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.4.0) (Commit: `b5aceba`)
- **本版核心演进摘要**：第二周收官版(v2.4.0)【形态A桌面封装完成】：上线基于PyWebView(Edge WebView2)的Windows独立原生桌面窗口App，内嵌自动空闲端口FastAPI服务线程、原生文件保存桥接(DesktopBridgeAPI)、关闭窗口安全回收后台进程与双击一键桌面启动器(.bat/.ps1)，形态A(桌面+Web双栖工作台)圆满闭环
- **本版严格双文件交付清单（位于 `iterations/v2.4.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v2.4.0/source_and_prompts_v2.4.0.py` (SHA256: `327c2599408fa649`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v2.4.0/test_cases_and_records_v2.4.0.docx` (SHA256: `e68655aef2aa3138`，测试通过率 **70/70 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v2.4.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v2.4.0 -->

---

<!-- VERSION_START: v2.6.0 -->
## 版本快照：v2.6.0

- **记录时间**：`2026-12-28 12:42:06 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.6.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.6.0) (Commit: `be09365`)
- **本版核心演进摘要**：第三周首发版(v2.6.0)【形态B启航】：基于D盘Flutter 3.50.2(Dart 3.14.2)新建跨平台Windows+Android工程(flutter_app/)，实现商业深浅双主题(ExecutiveTheme)、纯Dart REST+SSE流式客户端(BaAgentApiClient)、本地/局域网自动发现与离线Zero-PII演示模式，通过flutter analyze零告警、flutter test全绿及Dart<->Python实时SSE跨运行时握手验真
- **本版严格双文件交付清单（位于 `iterations/v2.6.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v2.6.0/source_and_prompts_v2.6.0.py` (SHA256: `efd06a9781dfd94b`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v2.6.0/test_cases_and_records_v2.6.0.docx` (SHA256: `b06710fd11f65018`，测试通过率 **73/73 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v2.6.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v2.6.0 -->

---

<!-- VERSION_START: v2.8.0 -->
## 版本快照：v2.8.0

- **记录时间**：`2026-12-28 12:54:05 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.8.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v2.8.0) (Commit: `e2cae3a`)
- **本版核心演进摘要**：【形态B核心界面】(v2.8.0)：Flutter端完整上线三大高管视图——①掌上高管驾驶舱（五大行业KPI磁贴、红黄绿异常预警卡、InteractiveViewer+CustomPainter手势缩放瀑布图与散点图）；②流式AI商业顾问页（语法高亮Python/SQL折叠卡与Critic审计徽章）；③移动端本地FIPS 180-4 SHA-256隐私脱敏向导（与Python哈希逐字节一致并直传FastAPI通过Zero-PII门控）
- **本版严格双文件交付清单（位于 `iterations/v2.8.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v2.8.0/source_and_prompts_v2.8.0.py` (SHA256: `c1522d1dcb326617`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v2.8.0/test_cases_and_records_v2.8.0.docx` (SHA256: `e600441afacf1674`，测试通过率 **75/75 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v2.8.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v2.8.0 -->

---

<!-- VERSION_START: v3.0.0 -->
## 版本快照：v3.0.0

- **记录时间**：`2026-12-28 13:22:12 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v3.0.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v3.0.0) (Commit: `55c5a09`)
- **本版核心演进摘要**：★【第三代里程碑】(v3.0.0)：实现形态A(桌面/Web)与形态B(Flutter)跨端SQLite会话状态指纹同步、双向高管看板(Pinboard)、四格式交付物一键生成与纯Dart字节级SHA-256下载验真；完成Android Release APK与Flutter Web原生真实编译打包验收
- **本版严格双文件交付清单（位于 `iterations/v3.0.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v3.0.0/source_and_prompts_v3.0.0.py` (SHA256: `a2cc88a7c2d243dd`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v3.0.0/test_cases_and_records_v3.0.0.docx` (SHA256: `c826ca1b20d81ee0`，测试通过率 **78/78 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v3.0.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
<!-- VERSION_END: v3.0.0 -->

---

<!-- VERSION_START: v3.2.0 -->
## 版本快照：v3.2.0

- **记录时间**：`2026-12-28 13:47:49 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v3.2.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v3.2.0) (Commit: `ee01040`)
- **本版核心演进摘要**：【多模态视觉与语音BI】(v3.2.0)：上线Gemini 4多模态财报/图表截图结构化识读+Python沙箱财务复算与Zero-PII视觉拦截引擎；上线Gemini Transcribe 1语音BI提问术语校准与Gemini 3.8 Flash TTS高管音频简报WAV合成，并在形态A与形态B双端同步集成
- **本版严格双文件交付清单（位于 `iterations/v3.2.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v3.2.0/source_and_prompts_v3.2.0.py` (SHA256: `5cdd678a32f17aee`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v3.2.0/test_cases_and_records_v3.2.0.docx` (SHA256: `806bce4818fe0a35`，测试通过率 **81/81 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v3.2.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_FILING_SCREENSHOT_V32` | multimodal_vision_ocr | **Class-S (Synthetic Financial Filing Chart Screenshot)**：5季度连锁饮品合成财报表与柱状图高清PNG截图（用于多模态OCR提取与沙箱复算） | `5行×5列` (2025Q3 ~ 2026Q3, 362B) | `generate_synthetic_filing_chart_image()` | ✅ PASS |
<!-- VERSION_END: v3.2.0 -->

---

<!-- VERSION_START: v3.4.0 -->
## 版本快照：v3.4.0

- **记录时间**：`2026-12-28 18:04:04 +0800`
- **GitHub 仓库与 Tag**：[https://github.com/xumy55235-boop/business-analysis-agent/tree/v3.4.0](https://github.com/xumy55235-boop/business-analysis-agent/tree/v3.4.0) (Commit: `a9b8443`)
- **本版核心演进摘要**：【校准评测台与企业级容错加固】(v3.4.0)：上线gemini-decision-1/2四维自动化校准评测台（数值勾稽/因果严谨/行动可执行/Zero-PII硬阻断）；实测1,000,000行DuckDB列式聚合亚秒级闭环；全面升级上传网关支持GBK/GB18030/UTF-8-SIG乱码分号货币CSV及合并单元格多级表头复杂Excel无损拍平
- **本版严格双文件交付清单（位于 `iterations/v3.4.0/`）**：
  1. **源代码 + 提示词合一可直跑单文件（`.py`）**：`iterations/v3.4.0/source_and_prompts_v3.4.0.py` (SHA256: `3364a367a4361900`，与仓库 `src/` 及 `prompts/` 100% 同步一致，已移出仓库隔离直跑验证通过)
  2. **测试用例 + 测试记录 + 数据合规审计（Word `.docx`）**：`iterations/v3.4.0/test_cases_and_records_v3.4.0.docx` (SHA256: `09124eaf1ec51c92`，测试通过率 **85/85 = 100.0%**)
- **同步工作流文件位置**：
  - 仓库内：`workflows/business_analysis_workflow.yaml` 及 `workflows/run_iteration_pipeline.ps1`
  - `Gemini` 文件夹独立文件：`商业分析智能体_工作流文件.yaml`

### `v3.4.0` 数据来源、规模、获取方式与隐私脱敏台账摘要

| 数据集标识 | 覆盖行业场景 | 数据来源类别与说明 | 数据规模 | 获取方式 | PII 隐私扫描 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁新零售与现制饮品 (Chain Retail & F&B) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：基于公开连锁饮品行业店龄与单店杯量分布生成的 60 家虚拟门店经营台账（零真实门店或个人数据） | `60行×7列` (2025-Q3 vs 2026-Q3 (12-Month YoY Window), 4311B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商与全渠道增长 (E-Commerce & Omnichannel Growth) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：涵盖短视频直播、搜索SEM、私域小程序等 6 大渠道的曝光、点击、毛GMV、退货率与投放花费汇总表（零用户明细） | `6行×8列` (2026-11 Single Month Campaign Summary, 597B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_SAAS_ACCOUNTS_V1` | 互联网与 SaaS 订阅经济 (SaaS & Subscription) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：80 个纯虚拟企业订阅编号（ENT-HASH-XXXX）的期初 MRR、增购与流失仿真队列（零真实企业或联系人信息） | `80行×5列` (2026-Q3 Subscription Cohort, 4988B) | `ba_agent.domain.multi_industry.generate_all_synthetic_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DIRTY_ORDERS_V2` | 全渠道连锁零售与电商订单流水 (Omnichannel Retail & Order Hygiene) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：含预置重复主键(35条)、缺失/非法日期(12条)、异常负金额/负数量废单(18条)及大额团单离群值(10条)的1,200行脏数据基准集 | `1200行×9列` (2026-07-01 to 2026-09-30 (2026-Q3 Daily Orders), 222476B) | `ba_agent.eda.data_hygiene.generate_dirty_omniretail_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_CUSTOMER_LIFECYCLE_V3` | 全行业高频会员生命周期与私域复购 (Customer Lifecycle, Cohort & RFM) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：覆盖600名脱敏会员、6个获客月度同期群(2026-04至2026-09)及5类典型用户画像的多期消费复购仿真流水（0真实隐私数据） | `2907行×7列` (2026-04-01 to 2026-09-28 (6-Month Multi-Cohort Window), 478034B) | `ba_agent.analytics.customer_lifecycle.generate_customer_lifecycle_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_AB_COUPON_EXP_V4` | 全渠道营销因果实验 (Marketing A/B Test — Skewed Spend & Conversion) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：1,600名脱敏用户的下午茶定向搭售券A/B实验数据（对照组/实验组各800人，含右偏客单价与转化标记，0隐私数据） | `1600行×4列` (2026-10-01 to 2026-10-14 (14-Day Randomized Experiment), 166532B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_STORE_DID_PANEL_V4` | 连锁零售加密开店分流双重差分评估 (Store Cannibalization DID Panel) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：120家存量老店(40家500m内新开加密姐妹店暴露组 vs 80家未受影响对照组)前后两期240行面板数据，内置+6%季节旺季混杂与-14%真实分流效应 | `240行×5列` (2026-Q2 (Pre) vs 2026-Q3 (Post) Balanced Store Panel, 12372B) | `ba_agent.analytics.causal_inference.generate_causal_ab_and_did_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_DAILY_DEMAND_V5` | 零售门店日度销量多因子预测 (Daily Store Demand Time-Series & Weather/Promo) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：180天门店日度杯量与星期效应、节假日、气温、降雨量及促销折扣多因子仿真序列（0个人数据） | `180行×9列` (2026-04-01 to 2026-09-27 (180-Day Daily Series), 14172B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_CHURN_FEATURES_V5` | 全行业会员30天流失预警与SHAP归因 (Customer Churn Prediction & SHAP) | **Class-S: Programmatic Synthetic Simulation (seed=42, Salted SHA-256 IDs)**：800名加盐SHA-256脱敏会员的近90天频次、距今未购天数、补贴依赖度、客诉次数与30天流失标签（0隐私数据） | `800行×7列` (2026-Q3 90-Day Behavioral Snapshot, 96132B) | `ba_agent.analytics.forecasting_ml.generate_forecasting_and_churn_benchmarks(seed=42)` | ✅ PASS |
| `SYNTH_ANOMALY_CUBE_V6` | 全行业多维经营异动根因自动下钻 (Multi-Dimensional Adtributor Cube) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：192个多维切片(4大区×3渠道×4品类×4城市线级)的预期与实际营收立方体，预置华东×外卖渠道-58%断崖式异动（0隐私数据） | `192行×6列` (2026-W42 Expected vs Actual Multi-Dim Cube, 15508B) | `ba_agent.analytics.finance_risk_rootcause.generate_root_cause_anomaly_benchmark(seed=42)` | ✅ PASS |
| `SYNTH_PEER_FILINGS_V8` | 现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark) | **Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)**：5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据） | `5行×8列` (FY2026 Illustrative Annual Benchmark, 624B) | `ba_agent.intel.market_rag.generate_market_intel_benchmarks()` | ✅ PASS |
| `SYNTH_DIM_STORES_V10` | 多表星型模型维度表：门店档案 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：15家虚拟门店的城市线级、店型(快取/旗舰/联营)与月租金维度表（主键 store_id，0隐私） | `15行×4列` (2026-10 Static Dimension Snapshot, 907B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_DIM_COUPONS_V10` | 多表星型模型维度表：营销券活动 (Star Schema Dimension) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：4类营销券(无券/9.9周券/下午茶/会员85折)折扣率维度表（主键 coupon_id，0隐私） | `4行×3列` (2026-10 Active Campaigns, 329B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_FACT_ORDERS_V10` | 多表星型模型事实表：订单流水 (Star Schema Fact) | **Class-S: Programmatic Synthetic Simulation (seed=42)**：300条含外键 store_id 与 coupon_id 的订单事实表，用于验证自动多表 DuckDB LEFT JOIN 无笛卡尔积膨胀（0隐私） | `300行×7列` (2026-10-01 to 2026-10-28, 28044B) | `ba_agent.graphs.langgraph_orchestrator.generate_multitable_retail_schema(seed=42)` | ✅ PASS |
| `SYNTH_CHANNEL_PNL_V12` | 全渠道零售与增长 (What-If 沙盘推演与指标语义层) | **Class-S (Programmatic Synthetic Data)**：10个全渠道（含2个刻意设定的亏损低效尾渠道）×12个月度经营损益台账，用于验证多轮What-If推演、价格弹性联动与YAML指标语义层 | `120行×11列` (2026-01 ~ 2026-12, 13188B) | `generate_channel_pnl_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_STORE_RADAR_V15` | 连锁新零售门店巡检 (Plotly 可视化与双引擎异常雷达) | **Class-S (Programmatic Synthetic Data)**：180家连锁门店月度经营KPI快照（含3家单维3-Sigma极端异常店与3家多维结构性亏损异常店），用于验证10类Plotly图表与双引擎异常雷达 | `180行×10列` (2026-12 月度门店快照, 17322B) | `generate_store_anomaly_radar_benchmark(seed=42) 程序化合成，无真实隐私字段` | ✅ PASS |
| `SYNTH_FILING_SCREENSHOT_V32` | multimodal_vision_ocr | **Class-S (Synthetic Financial Filing Chart Screenshot)**：5季度连锁饮品合成财报表与柱状图高清PNG截图（用于多模态OCR提取与沙箱复算） | `5行×5列` (2025Q3 ~ 2026Q3, 362B) | `generate_synthetic_filing_chart_image()` | ✅ PASS |
| `SYNTH_MILLION_ROW_ORDERS_V34` | enterprise_scale_duckdb | **Class-S (DuckDB Vectorized 1M-Row Synthetic Benchmark)**：1,000,000行全渠道门店交易流水压测表（DuckDB列式内存引擎零循环生成） | `1000000行×7列` (高并发百万行基准压测, 56000000B) | `run_million_row_duckdb_benchmark(row_count=1000000)` | ✅ PASS |
<!-- VERSION_END: v3.4.0 -->
