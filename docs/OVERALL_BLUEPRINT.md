# 基于代码执行的综合性商业分析智能体 —— 整体设计与实施大纲（V2 全面规范核定版）

> **文档状态**：✅ **已纳入四大补充铁律（跨行业场景扩展 + 每次迭代独立可直接运行单文件 + 工作流文件持久化 + 数据来源/规模披露与严禁未脱敏隐私数据红线）**  
> **主力模型**：Google Gemini 4 系列（`google-genai >= 3.5.0`：`gemini-4-carbon` / `gemini-4-argon` / `gemini-4-hydrogen` / `gemini-decision-1`）  
> **公开 GitHub 仓库**：https://github.com/xumy55235-boop/business-analysis-agent  
> **核心工程与档案入口**：
> - 本地代码与历次严格双文件迭代包目录：[business-analysis-agent/iterations](file:///c:/Users/徐铭阳/Documents/Gemini/business-analysis-agent/iterations)
> - `Gemini` 目录独立工作流文件：[商业分析智能体_工作流文件.yaml](file:///c:/Users/徐铭阳/Documents/Gemini/商业分析智能体_工作流文件.yaml)
> - 仓库工作流定义目录：[business-analysis-agent/workflows](file:///c:/Users/徐铭阳/Documents/Gemini/business-analysis-agent/workflows)
> - 全生命周期总索引活文档：[智能体版本演进_提示词源码与测试全量档案.md](file:///c:/Users/徐铭阳/Documents/Gemini/智能体版本演进_提示词源码与测试全量档案.md)
> - 三周完整迭代与 App 产品化排期：[三周完整迭代与App产品化制作流程规划.md](file:///c:/Users/徐铭阳/Documents/Gemini/三周完整迭代与App产品化制作流程规划.md)

---

## 一、 项目愿景与四大工程铁律

本项目采用 **Code-Act（代码驱动执行）+ Gemini 4 Multi-Agent（多智能体协同）** 构建企业级综合性商业分析智能体，并严格执行以下 **四大工程铁律**：

1. **零无据数字铁律（Zero-Unbacked-Numbers）**：一切统计指标、增长拆解、漏斗归因、财务测算、显著性检验与预测模型，均由智能体编写 **Python / DuckDB SQL** 代码在沙箱中真实运行得出，严禁大模型心算捏造数字。
2. **每次迭代“严格双文件交付（`.py` 源码提示词 + `.docx` Word 测试档案）”铁律**：
   * 每一次版本迭代在 `iterations/<版本号>/` 下**严格拆分为且仅包含 2 个独立文件**：
     1. **文件一：`source_and_prompts_<版本号>.py`（源代码 + 提示词合一 Python 文件）**——将当版全部角色提示词（`prompts/*.yaml`）与仓库核心源代码（`src/ba_agent/**/*.py`）100% 同步封存在同一个 `.py` 文件中（绝不混入测试用例或测试记录），剔除内部包路径依赖，保证单独取出来放到任意 Python 环境下均可直接运行（`python source_and_prompts_<版本号>.py`）。
     2. **文件二：`test_cases_and_records_<版本号>.docx`（测试用例 + 测试记录 Word 文件）**——采用原生 Microsoft Word (`.docx`) 表格与代码块排版，完整收录当版全部测试用例清单、可复制测试源码、逐条实测执行记录、原始终端日志以及本版数据来源/规模/脱敏合规审计表。
3. **双位置工作流持久化铁律（Dual-Location Workflow Persistence）**：
   * 工作流文件除了完整保存在 GitHub 仓库的 `workflows/` 目录下（`workflows/business_analysis_workflow.yaml`、`workflows/run_iteration_pipeline.ps1`、`workflows/github_ci_workflow.yml`），**同时在您的 `Gemini` 文件夹根目录下单独建立并自动同步一份独立工作流文件 `Gemini/商业分析智能体_工作流文件.yaml`**。
4. **数据来源透明披露与隐私脱敏红线铁律（Data Provenance & Zero-PII Redline）**：
   * **强制三要素披露**：每一次迭代测试与更新，必须在测试记录中明确说明所用数据的 **① 数据来源（Source）、② 数据规模（Scale：表数/行数/列数/时间跨度/体积）、③ 获取或生成方式（Acquisition Method）**。
   * **严禁未脱敏隐私数据**：严禁使用、存储或上传任何含真实个人身份信息（姓名、手机号、身份证号、邮箱、银行卡号、精确住址、设备明文 ID）或未脱敏企业商业机密的数据；系统内置 **代码级 PII 隐私扫描拦截器**，一旦检测到疑似未脱敏隐私字段或明文敏感数据，自动阻断执行与 GitHub 提交。

---

## 二、 聚焦业务场景扩展：五大核心行业商业分析矩阵

在保留“瑞幸咖啡式连锁新零售”深度能力的基础上，将智能体的聚焦场景适当扩展为覆盖现代商业主流业态的 **五大跨行业分析矩阵**，实现“通用底座 + 行业专业算子”双层架构：

| 行业业态板块 | 代表性企业/业务形态 | 核心商业分析命题与内置量化模型 |
| :--- | :--- | :--- |
| **1. 连锁新零售、餐饮与大消费 (Chain Retail, F&B & FMCG)** | 瑞幸咖啡、霸王茶姬、山姆/名创优品、快消品牌 | **单店经济模型（Store UE）**（日杯量/单量、吊牌价 vs 券后实收 ASP、COGS、租金人工、盈亏平衡点与回本周期）、**同店销售增长率（SSSG 量价拆解）**、加密开店分流评估（Cannibalization）、门店级日度销量与鲜食/原料损耗预测 |
| **2. 平台电商、全渠道增长与 DTC 品牌 (E-Commerce & Growth Marketing)** | 综合电商、抖音/快手直播电商、跨境 DTC 独立站 | **多渠道投流归因与营销 ROI/ROAS**（付费流量 vs 自然流量、CPA/CAC）、**AARRR 全链路转化漏斗**、大促 GMV 净额拆解（剔除退货率/拒收率后的净营收与净毛利）、购物篮连带率（Market Basket Lift）、RFM 会员分层与优惠券价格弹性 A/B Test |
| **3. 互联网、SaaS 软件与订阅经济 (SaaS, TMT & Subscription)** | 企业级 SaaS、AI 订阅产品、内容付费平台 | **ARR / MRR 经常性收入瀑布拆解**（New 新增 + Expansion 增购 - Contraction 缩减 - Churn 流失）、**NDR（净收入留存率）与 GDR（毛留存率）**、LTV / CAC 与 CAC 回收期（Payback Months）、**Rule of 40** 健康度评估、同期群功能留存（Cohort） |
| **4. 制造业、供应链与 ToB 企业经营 (Manufacturing, Supply Chain & B2B)** | 智能制造、消费电子代工、工业品经销与物流供应链 | **量本利分析（CVP：固定成本/变动成本/边际贡献率/安全边际率）**、标准成本差异拆解（材料价差与量差、产能利用率摊薄效应）、**营运资金周转效率（DIO 库存周转天数 / DSO 应收天数 / DPO 应付天数 / CCC 现金转换周期）**、大客户帕累托（80/20）集中度与回款账龄风险 |
| **5. 企业战略投研、财务三表尽调与赛道研究 (Corporate Finance & Market Strategy)** | 上市公司财报对标、新业务立项可研、PE/VC 商业尽调 | **财务三表勾稽与杜邦 ROE 多层拆解**、**DCF / NPV / IRR 现金流折现估值**、单变量/双变量敏感性矩阵与蒙特卡洛（Monte Carlo）风险模拟、**TAM / SAM / SOM 市场空间测算**、跨上市公司公开财报与行业宏观对标（带权威 URL 溯源） |

---

## 三、 系统技术架构与多智能体工作流设计

### 3.1 多智能体协同编排拓扑（已固化为 `workflows/` 标准工作流文件）

```mermaid
flowchart TD
    Input["用户输入：跨行业商业问题 + 数据源"] --> PrivacyGate["0. 数据合规与 PII 脱敏守卫 (Privacy & PII Scanner)<br/>拦截手机号/身份证/邮箱/银行卡明文 · 校验数据血缘登记"]
    
    PrivacyGate -- "检测到未脱敏隐私 (HARD BLOCK)" --> RejectPII["阻断运行并提示脱敏规范"]
    PrivacyGate -- "合规放行" --> Orchestrator["1. 总控商业分析师 (gemini-4-carbon)<br/>识别所属行业业态 · MECE 假设树拆解 · 生成 DAG 工作流"]
    
    Orchestrator --> DataCoder["2. 代码与量化建模智能体 (gemini-4-argon)<br/>调用五大行业算子 · 编写 DuckDB SQL & Python 代码"]
    Orchestrator --> Researcher["3. 市场与财报情报智能体 (gemini-4-hydrogen)<br/>Tavily 深度检索 · AkShare/yfinance 公开财报与宏观数据"]
    
    DataCoder --> Sandbox["有状态代码执行沙箱 (Stateful Python / DuckDB Sandbox)<br/>AST 安全守卫 · Pandas/Polars · Statsmodels · LightGBM · Plotly"]
    Sandbox -- "报错 Traceback (自愈重试 <= 3 次)" --> DataCoder
    Sandbox -- "精确数值表 / 统计检验结果 / 图表工件" --> Critic["4. 质检与财务审计智能体 (gemini-4-carbon / gemini-decision-1)<br/>跨行业勾稽核验 · 统计显著性审计 · 辛普森悖论排查 · 引用溯源"]
    Researcher -- "带公开 URL 溯源的行业与财报数据" --> Critic
    
    Critic -- "AUDIT_REJECTED (打回修正口径或重算)" --> Orchestrator
    Critic -- "AUDIT_PASSED" --> Reporter["5. 咨询报告合成智能体 (gemini-4-carbon)<br/>金字塔原理叙事 · 量化落地策略 · 附数据来源与规模声明"]
    
    Reporter --> Output["交付物：咨询级报告 (HTML/PDF/PPTX/MD) + 带公式 Excel 底稿 + 完整可复现单文件代码"]
```

---

## 四、 每次迭代的独立文件封装、工作流保存与目录规范

为确保**“任何人在任何时候打开任意一个历史版本，都能把代码直接复制到 Python 环境一键跑通，且工作流、测试记录与数据来源一目了然”**，仓库确立如下双轨目录规范：

```text
Gemini/                                       # 您的外层工作根目录
├── 综合性商业分析智能体_整体设计大纲.md         # 本整体设计大纲
├── 商业分析智能体_工作流文件.yaml               # ★ 单独建在 Gemini 目录下的独立全链路工作流文件（每次迭代自动同步）
├── 智能体版本演进_提示词源码与测试全量档案.md   # 全局版本演进总索引镜像
└── business-analysis-agent/                  # GitHub 公开仓库本地目录
    ├── docs/
    │   ├── OVERALL_BLUEPRINT.md              # 整体设计大纲（仓库同步副本）
    │   └── ITERATION_AND_TEST_ARCHIVE.md     # 全局版本演进总索引
    ├── workflows/                            # ★ 仓库内工作流目录
    │   ├── business_analysis_workflow.yaml   # 多智能体运行 DAG 与迭代工程流水线定义
    │   ├── run_iteration_pipeline.ps1        # 一键规范扫描、Pytest、双文件生成与隔离直跑验证脚本
    │   └── github_ci_workflow.yml            # GitHub Actions 持续集成工作流模板
    ├── iterations/                           # ★ 按版本号独立封存的“严格双文件”目录
    │   ├── v0.1.2/ .. v2.6.0/
    │   └── v2.8.0/
    │       ├── source_and_prompts_v2.8.0.py          # ★【文件 1：源码+提示词合一 .py】与仓库代码 100% 一致，取出可在任意 Python 环境直接运行！
    │       └── test_cases_and_records_v2.8.0.docx    # ★【文件 2：测试用例+测试记录 .docx】原生 Word 文档（含数据来源/规模/零隐私脱敏台账）
    ├── prompts/                              # 模块化工程的多角色 YAML 提示词
    ├── src/ba_agent/                         # 模块化工程源码包
    ├── tests/                                # 模块化工程 Pytest 自动化测试套件
    └── scripts/
        └── build_iteration_bundle.py         # 严格双文件 (.py + .docx) 构建器与工作流同步脚本
```

### 4.1 严格双文件交付物的工程校验标准
1. **文件 1（`source_and_prompts_<version>.py`）**：
   - 自动提取仓库 `prompts/*.yaml` 全文与 `src/ba_agent/**/*.py` 全部模块源码（记录逐模块 SHA-256 指纹确保与仓库 100% 同步一致），绝不混杂测试代码；
   - 剔除所有 `from ba_agent...` 内部相对路径耦合，每次构建后自动复制到仓库外的临时隔离目录直接执行 `python source_and_prompts_<version>.py` 验证即拷即跑。
2. **文件 2（`test_cases_and_records_<version>.docx`）**：
   - 原生 Word 文档，包含五大固定章节：① 版本元信息与源码一致性 SHA-256 核验表；② 本版数据来源、规模、获取方式与严禁未脱敏隐私数据（Zero-PII）合规审计表；③ 测试用例清单与逐条耗时/实测结果明细表；④ 完整可复制的自动化测试用例源代码；⑤ 终端原始测试执行日志。

---

## 五、 数据来源、规模披露与隐私合规脱敏红线规范

### 5.1 允许接入的三类合规数据源
1. **类别 S（Synthetic 确定性程序合成仿真数据）**：基于公开行业均值参数（如连锁门店杯量分布、SaaS 订阅留存衰减曲线、制造业 BOM 成本结构）通过固定随机种子生成的纯虚拟仿真数据——**用于核心算法准确性回归测试，零真实隐私风险**。
2. **类别 P（Public 官方公开财报与宏观统计数据）**：通过 `akshare`、`yfinance` 或官方披露渠道获取的上市公司公开季报/年报（SEC / 港交所 / 沪深交易所）及国家统计局公开宏观经济数据——**强制记录接口名称、查询时间范围与官方出处链接**。
3. **类别 O / A（Open-Source / Anonymized 开源基准集或经严格不可逆脱敏的业务数据）**：
   * 开源数据集须具备明确开源许可证（如 CC-BY / MIT / UCI Machine Learning Repository）；
   * 若未来您导入自有业务表格进行分析，必须先经过本地脱敏流水线处理：**直接标识符（姓名、手机、身份证、邮箱、详细地址）一律剔除或做加盐 SHA-256 不可逆哈希**，且原始业务数据存放于 `.gitignore` 严格排除的本地隔离目录（`D:\dev\ba_agent_workspace\private_local_only`），**绝对禁止随代码提交至 GitHub 公共仓库**。

### 5.2 每次迭代测试报告必填的《数据血缘与合规审计表》模板

每次版本更新生成的 Word 档案 `iterations/<version>/test_cases_and_records_<version>.docx` 及全局总档案中，必须包含如下标准披露表：

| 数据集标识 | 适用行业场景 | 数据来源类别 | 数据规模（行数 × 列数 / 时间跨度 / 内存体积） | 获取或生成方式（可复现命令/函数） | PII 隐私脱敏扫描结果 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SYNTH_RETAIL_STORES_V1` | 连锁零售与现制饮品 | 类别 S：程序合成仿真 | 120 家门店 × 10 列（跨度 24 个月，约 18 KB） | 内置 `generate_synthetic_retail_stores(seed=42)` | ✅ 0 敏感字段（PASS） |
| `SYNTH_ECOM_CHANNELS_V1` | 平台电商全渠道投流 | 类别 S：程序合成仿真 | 6 大投放渠道 × 9 列（月度汇总，约 4 KB） | 内置 `generate_synthetic_ecommerce_channels(seed=42)` | ✅ 0 敏感字段（PASS） |
| `SYNTH_SAAS_ARR_V1` | SaaS 软件订阅留存 | 类别 S：程序合成仿真 | 200 家企业客户 × 8 列（季度队列，约 22 KB） | 内置 `generate_synthetic_saas_cohorts(seed=42)` | ✅ 0 敏感字段（PASS） |
| `SYNTH_MFG_CVP_V1` | 制造业量本利与周转 | 类别 S：程序合成仿真 | 4 条产线 × 11 列（季度经营台账，约 5 KB） | 内置 `generate_synthetic_manufacturing_lines(seed=42)` | ✅ 0 敏感字段（PASS） |

---

## 六、 已部署完毕的 D 盘工具链与分阶段迭代路线图

### 6.1 D 盘运行环境（已全部就绪）
* **命令行工具**：`D:\dev\tools\gh\bin\gh.exe` (`2.106.1`)、`D:\dev\tools\uv\bin\uv.exe` (`0.13.13`)、`D:\dev\tools\pandoc\bin\pandoc.exe` (`3.14`)
* **Python 3.12 运行时与虚拟环境**：`D:\dev\tools\uv\python` (`3.12.16`) + `D:\dev\venvs\business-analysis-agent`（159 个核心分析包，含 `google-genai 3.8.0`、`langgraph 1.2.25`、`duckdb 2.0.1`、`polars 2.2.0`、`pandas 3.1.2`、`akshare 1.20.75`、`plotly 7.2.0` 等）
* **浏览器渲染内核与沙箱目录**：`D:\dev\tools\ms-playwright` + `D:\dev\ba_agent_workspace`
* **Antigravity 平台插件**：`Gemini API`（已启用）、`Tavily`（已启用）

### 6.2 四代演进总路线图（迈向 `v3.5.0` 形态 A + 形态 B 双端旗舰版）
> 完整 19 个高密度小版本的逐版排期、功能清单与双端 App 架构详见：[三周完整迭代与App产品化制作流程规划.md](file:///c:/Users/徐铭阳/Documents/Gemini/三周完整迭代与App产品化制作流程规划.md)

* ✅ **基线代（`v0.1.0` → `v0.2.0` — 已完成）**：D 盘全套 Python 3.12 与 Flutter 3.50 环境就绪、五大跨行业基础算子、Zero-PII 隐私扫描红线、多格式脏数据清洗对账引擎、五阶段 Code-Act 报错自愈闭环、双文件（`.py` + `.docx`）交付流水线及 GitHub + 课程 Gitea 双库打通（16/16 测试通过）。
* ✅ **第一代（第 1 周 `12.14 ~ 12.20` | `v0.3.0` → `v1.2.0`，已全部完成，47/47 测试通过）**：✅ Cohort/RFM/帕累托基尼（`v0.3.0`）、✅ A/B Test/弹性/DID（`v0.4.0`）、✅ SARIMAX/LightGBM/SHAP（`v0.5.0`）、✅ 财务三表杜邦/万次蒙特卡洛/Adtributor 异动下钻（`v0.6.0`）、✅ Tavily 联网 + 公开财报 + 本地研报 Hybrid RAG（`v0.8.0`）、✅ LangGraph 五大智能体并行协同状态机正式版 + 多表自动外键发现与 DuckDB JOIN + Critic 打回重算闭环（`v1.0.0`）、✅ 多轮有状态 What-If 反事实沙盘推演与企业 YAML 指标语义层（`v1.2.0`）。
* ✅ **第二代（第 2 周 `12.21 ~ 12.27` | `v1.5.0` → `v2.4.0`，已全部完成，70/70 测试通过）**：✅ 10 类 Plotly 智能商业图表与 3-Sigma/孤立森林异常巡检雷达（`v1.5.0`）、✅ HTML 看板 / 高清 PDF / 金字塔 PPTX / 带原生公式 Excel 四格式一键导出（`v1.8.0`）、✅ ★ FastAPI SSE/WebSocket 异步流式服务内核 + SQLite 持久化 + 本地一键 SHA-256 隐私脱敏网关（`v2.0.0`）、✅ **【形态 A 核心成型】三栏式高颜值深浅双主题 Web 工作台前端（`v2.2.0`）**、✅ **【形态 A 高阶交互】7 维可视化 What-If 滑块沙盘（含 WACC 联动估值）与 SQLite 持久化高管自定义大屏（`v2.3.0`）**、✅ **【形态 A 桌面封装完成】PyWebView Windows 独立原生桌面窗口 App 与双击一键启动器（`v2.4.0`）**。
* 🚧 **第三代（第 3 周 `12.28 ~ 01.03` | `v2.6.0` → `v3.5.0`，进行中）**：✅ **【形态 B 启航】Flutter 3.50 跨平台 Windows + Android 工程与纯 Dart SSE/REST 流式通信层（`v2.6.0`）**、✅ **【形态 B 核心界面】掌上高管驾驶舱、语法高亮代码透视顾问与纯 Dart 本地 SHA-256 隐私脱敏向导（`v2.8.0`）**、✅ **★【第三代里程碑】形态 A + 形态 B 跨端 SQLite 会话状态指纹同步、双向高管看板、四格式交付物字节级 SHA-256 下载验真与原生 Android Release `.apk`（47.5 MB）实测编译打包（`v3.0.0`）**、✅ **【多模态视觉与语音 BI】Gemini 4 财报/图表截图结构化识读与沙箱复算、语音 BI 提问术语校准及高管 WAV 音频简报双端播报（`v3.2.0`，81/81 测试通过）**、🔜 **`gemini-decision-1` 自动化校准评测台与百万行大表/复杂 Excel 容错加固（`v3.4.0`）**、**一键全自动行业深度尽调旗舰模式与 85+ 项全栈压测收官发布（`v3.5.0`）**。
