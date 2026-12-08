# 基于代码执行的综合性商业分析智能体 —— 整体设计与实施大纲（已核定执行版）

> **文档状态**：✅ **已根据您的审核意见完成环境部署（全量挂载于 D 盘）、Gemini 4 优先架构锁定、公开 GitHub 建库及 `v0.1.0` 基线归档**  
> **主力模型**：Google Gemini 4 系列（`google-genai >= 3.5.0`，`gemini-4-carbon` / `gemini-4-argon` / `gemini-4-hydrogen` / `gemini-decision-1`）  
> **核心行业标杆范式**：**高频连锁新零售与现制饮品企业（以瑞幸咖啡 Luckin Coffee 为核心标杆）** + 通用企业经营分析  
> **公开 GitHub 仓库**：https://github.com/xumy55235-boop/business-analysis-agent  
> **全生命周期版本演进与测试活文档**：
> - 仓库内主档：[ITERATION_AND_TEST_ARCHIVE.md](file:///c:/Users/徐铭阳/Documents/Gemini/business-analysis-agent/docs/ITERATION_AND_TEST_ARCHIVE.md)
> - `Gemini` 目录实时镜像：[智能体版本演进_提示词源码与测试全量档案.md](file:///c:/Users/徐铭阳/Documents/Gemini/智能体版本演进_提示词源码与测试全量档案.md)

---

## 一、 项目定位与核心设计理念

传统大模型在做商业分析时，极易出现**“算术幻觉、口径混同（如把新开门店营收混入同店增长）、结论空泛、无法复现”**四大痛点。本项目采用 **Code-Act（代码驱动执行）+ Gemini 4 Multi-Agent（多智能体协同）+ Zero-Unbacked-Numbers（零无据数字）** 的工程范式：

1. **一切定量结论必经代码计算**：任何统计指标、同店同比（SSSG）、单店损益盈亏平衡点、优惠券价格弹性、A/B 检验与预测曲线，均由智能体动态编写 **DuckDB SQL / Python** 代码在有状态沙箱中真实运行得出，严禁大模型心算捏造数字。
2. **高度契合“瑞幸咖啡式”高频连锁新零售企业的深度经营逻辑**：将万店连锁企业最核心的**“门店选址与单店 UE、加密分流评估、9.9 元券补贴效率与私域复购、爆品研发连带、门店级原料预测、同行财报对标”**内置为标准领域分析包（Domain Pack），同时向下兼容通用零售、电商与企业财务分析。
3. **自愈与独立审计闭环（Self-Healing & Critic）**：代码报错自动捕获 Traceback 修正重试；独立质检角色（Critic Agent）对财务勾稽关系、量纲单位、辛普森悖论及外部数据 URL 溯源进行严苛复核。
4. **GitHub + 版本活文档 100% 全链路追溯**：每一版迭代的代码、全角色提示词（Prompt）、核心源码快照、测试用例与实测日志均自动写入活文档并推送至公开 GitHub 仓库。

---

## 二、 核心业务场景深耕：以“瑞幸咖啡”为标杆的六大商业分析域

针对类似**瑞幸咖啡（Luckin Coffee）**这类“高频消费、万店直营+联营扩张、强数字化私域、高频爆品迭代”的现代商业体，智能体重点构建以下六大深度分析能力：

| 商业分析域 | 典型高价值业务问题（瑞幸咖啡标杆场景） | 底层代码执行与量化建模方法 |
| :--- | :--- | :--- |
| **1. 数据探查与经营脏数据治理 (EDA & Data Hygiene)** | POS 订单流水中是否存在测试废单、未核销退单、异常负金额或门店编码重复？ | DuckDB + Polars 多表主键完整性校验、时间序列断档检测、极端离群单清洗与清洗前后差异审计表 |
| **2. 门店经营、单店经济模型与同店归因 (Store UE, SSSG & Cannibalization)** | 某区域门店经营利润率为何下滑？是杯量下降、9.9 元券拉低实收杯单价（ASP），还是租金/人工刚性上涨？加密开新店对 500 米内老店分流了多少杯量？ | 单店月度 P&L 测算（吊牌 GMV vs 实收净额、COGS、租金、人工、折旧、日均盈亏平衡杯量、Capex 回本周期）；严格锁定成熟店（营业 ≥12 个月）的 **SSSG 量价拆解**；商圈距离矩阵分流率建模 |
| **3. 私域用户增长、复购留存与券补贴效率 (MTUs, Cohort & Coupon ROI)** | 9.9 元店庆周券究竟带来了增量毛利，还是侵蚀了原本愿意付 14~16 元的老客利润？哪类沉睡会员最值得发券唤醒？ | 月均交易用户（MTUs = 新客 + 留存老客 + 唤醒客）拆解、月度同期群复购留存热力图（Cohort）、RFM 客户价值分层、价格弹性系数测算、发券实验 **A/B Test 显著性检验（置信区间 + p 值）** |
| **4. 爆品矩阵、连带率与生命周期分析 (Product Mix & Menu Engineering)** | 新品（如生椰拿铁/联名款）上新首周复购率如何？是否带动了烘焙轻食连带购买？哪些长尾低效 SKU 应当下架？ | 波士顿产品矩阵（销量 × 毛利率象限）、购物篮关联规则（连带率 Lift）、新品尝鲜客向常驻客转化漏斗 |
| **5. 门店级销量预测与供应链补货测算 (Demand Forecasting & Inventory)** | 下周降温+节假日各城市门店预计消耗多少升鲜奶与咖啡豆？如何平衡缺货损失与鲜奶报损率？ | 融合星期效应、节假日、气温降水与大促特征的时间序列及机器学习预测（SARIMAX / LightGBM + SHAP 归因）、安全库存与报损成本模拟 |
| **6. 上市公司财报三表与赛道竞品情报 (Financials & Competitive Intel)** | 瑞幸咖啡对比星巴克中国、库迪咖啡、蜜雪冰城、霸王茶姬的开店速度、自营门店利润率与供应链壁垒有何异同？现制咖啡下沉市场空间（TAM/SAM/SOM）有多大？ | Tavily 深度联网检索 + AkShare / yfinance 上市公司历年财报拉取、三表勾稽比率对比、波特五力/SWOT 分析（强制附带真实财报/研报 URL 溯源） |

---

## 三、 系统技术架构与 Gemini 4 模型路由设计

### 3.1 多智能体协同与代码沙箱工作流

```mermaid
flowchart TD
    User["用户输入：商业分析问题 + 门店/订单/财务数据 / 竞品主题"] --> Orchestrator["1. 总控商业分析师 (gemini-4-carbon)<br/>MECE 假设树拆解 · 连锁新零售框架映射 · DAG 计划"]
    
    Orchestrator --> DataCoder["2. 代码与量化建模智能体 (gemini-4-argon)<br/>编写 DuckDB SQL & Python 分析代码"]
    Orchestrator --> Researcher["3. 市场与财报情报智能体 (gemini-4-hydrogen)<br/>Tavily 深度检索 · AkShare/yfinance 财报与宏观数据"]
    
    DataCoder --> Sandbox["有状态代码执行沙箱 (Stateful Python / DuckDB Sandbox)<br/>AST 安全守卫 · Pandas/Polars · Statsmodels · LightGBM · Plotly"]
    Sandbox -- "报错 Traceback (自动自愈调试 <= 3 次)" --> DataCoder
    Sandbox -- "精确数值表 / 统计检验结果 / 图表工件" --> Critic["4. 质检与财务审计智能体 (gemini-4-carbon / gemini-decision-1)<br/>勾稽闭合核验 · SSSG/ASP 口径审计 · 辛普森悖论排查 · 引用核验"]
    Researcher -- "带 URL 溯源的竞品与财报数据表" --> Critic
    
    Critic -- "AUDIT_REJECTED (打回重算或补查证据)" --> Orchestrator
    Critic -- "AUDIT_PASSED" --> Reporter["5. 咨询报告合成智能体 (gemini-4-carbon)<br/>金字塔原理叙事 · 可落地量化策略建议 · 多格式导出"]
    
    Reporter --> Output["最终交付物：管理层商业分析报告 (HTML/PDF/PPTX/MD)<br/>+ 带公式 Excel 测算底稿 + 完整可复现实验代码"]
```

### 3.2 Gemini 4 官方 SDK 分级路由策略
基于官方最新 `google-genai`（Interactions API），针对不同认知负载精准匹配模型：
* **`gemini-4-carbon`**（旗舰深度推理）：担任 **总控规划师（Orchestrator）**、**财务质检审计官（Critic Auditor）** 与 **咨询报告合成师（Report Synthesizer）**，确保假设拆解严密、审计零疏漏、报告具备管理咨询合伙人水准。
* **`gemini-4-argon`**（高效代码与生产闭环）：担任 **数据与代码执行智能体（Code-Act Analyst）**，高性价比、低延迟完成多轮 SQL/Python 编写与报错自愈。
* **`gemini-4-hydrogen`**（高速均衡多模态）：担任 **市场与行业情报智能体（Market Researcher）**，快速并发处理大量网页抽取与竞品财报摘要。
* **`gemini-decision-1`**（零输出 Token 概率校准决策）：用于自动化评测门控与质检打分（`client.decisions.create`）。

---

## 四、 已安装完毕的 D 盘工具链、插件与依赖清单（实测台账）

按照您的要求，**所有新增命令行程序、Python 3.12 运行时、包缓存、项目独立虚拟环境及浏览器渲染内核均已 100% 安装在 `D:\dev\` 目录下**，不占用 C 盘空间。

### 4.1 D 盘系统级命令行程序与运行环境

| 组件名称 | 状态 | 实测版本 | D 盘安装路径 / 环境变量配置 |
| :--- | :---: | :---: | :--- |
| **GitHub CLI (`gh`)** | ✅ 已装 | `2.106.1` | `D:\dev\tools\gh\bin\gh.exe`（已加入用户 `PATH`，已认证 `xumy55235-boop`） |
| **`uv` 包与环境管理器** | ✅ 已装 | `0.13.13` | `D:\dev\tools\uv\bin\uv.exe`（`UV_CACHE_DIR`、`UV_TOOL_DIR` 全指向 `D:\dev\tools\uv`） |
| **Python 3.12 独立运行时** | ✅ 已装 | `3.12.16` | `D:\dev\tools\uv\python`（`UV_PYTHON_INSTALL_DIR`） |
| **项目独立 Python 虚拟环境** | ✅ 已装 | 159 个核心包 | `D:\dev\venvs\business-analysis-agent` |
| **Playwright Chromium 内核** | ✅ 已装 | `159.0.8154.6` | `D:\dev\tools\ms-playwright`（`PLAYWRIGHT_BROWSERS_PATH`） |
| **Pandoc 文档转换引擎** | ✅ 已装 | `3.14` | `D:\dev\tools\pandoc\bin\pandoc.exe`（已加入用户 `PATH`） |
| **沙箱运行工作目录** | ✅ 已建 | - | `D:\dev\ba_agent_workspace` |

### 4.2 已启用的 Antigravity 平台插件
* ✅ **Gemini API**（`antigravity-plugins-official/plugin/gemini-api`）：提供 Gemini 4 Interactions API 与 Agent 最新官方规范。
* ✅ **Tavily**（`antigravity-plugins-partners/plugin/tavily`）：提供行业规模、竞品门店动态与研报联网深度检索能力。

### 4.3 已安装就绪的 Python 核心库版本摘录（位于 `D:\dev\venvs\business-analysis-agent`）
* **模型与智能体编排**：`google-genai 3.8.0`、`langgraph 1.2.25`、`langchain-core 1.9.2`、`pydantic 2.14.4`
* **数据沙箱与高性能引擎**：`duckdb 2.0.1`、`polars 2.2.0`、`pandas 3.1.2`、`pyarrow 26.0.1`、`jupyter-client 8.10.0`、`ipykernel 7.4.0`
* **统计检验、机器学习与归因**：`scipy`、`statsmodels`、`scikit-learn`、`lightgbm 4.7.0`、`shap`
* **金融财报与外部情报采集**：`akshare 1.20.75`、`yfinance`、`tavily-python`、`trafilatura`、`httpx 0.29.0`
* **可视化报告与 Web 工作台**：`plotly 7.2.0`、`matplotlib 3.11.2`、`seaborn`、`python-pptx`、`openpyxl 3.1.5`、`xlsxwriter`、`playwright 1.65.3`、`fastapi 0.165.2`、`streamlit`
* **自动化测试与代码质量**：`pytest 9.2.0`、`pytest-asyncio 1.5.0`、`pytest-cov 7.1.0`、`ruff`

---

## 五、 GitHub 公开仓库治理与全量活文档规范（已落地上线）

### 5.1 公开 GitHub 仓库信息
* **仓库地址**：https://github.com/xumy55235-boop/business-analysis-agent （Public 公开库）
* **本地代码仓路径**：[business-analysis-agent](file:///c:/Users/徐铭阳/Documents/Gemini/business-analysis-agent)
* **首版基线 Tag**：`v0.1.0`

### 5.2 每一次迭代强制执行的“四步闭环 SOP”
后续从 `v0.2.0` 到 `v1.0.0` 的每一次功能开发或提示词调优，均严格遵循以下自动化流程：
1. **编码与提示词迭代**：在 `src/ba_agent/` 更新代码，在 `prompts/*.yaml` 更新角色提示词（附版本号）。
2. **新增/执行自动化测试用例**：在 `tests/` 中编写覆盖标准业务场景与边界异常的 Pytest 测试用例（含瑞幸式门店经营基准数据断言）。
3. **一键生成并校验《版本演进与测试全量档案》**：
   运行 `scripts/update_archive.py --version vX.Y.Z --summary "..."`，脚本将自动执行全量 Pytest，并把**本版全量提示词全文（含 SHA256 指纹）、核心源代码全文、测试用例源码以及真实终端测试通过率日志**固化追加至：
   * 仓库内：[docs/ITERATION_AND_TEST_ARCHIVE.md](file:///c:/Users/徐铭阳/Documents/Gemini/business-analysis-agent/docs/ITERATION_AND_TEST_ARCHIVE.md)
   * `Gemini` 文件夹实时镜像：[智能体版本演进_提示词源码与测试全量档案.md](file:///c:/Users/徐铭阳/Documents/Gemini/智能体版本演进_提示词源码与测试全量档案.md)
   *(注：采用 `<!-- VERSION_START: vX.Y.Z -->` 锚点分块设计，新版本永远向后追加，历史每一版的提示词、源码与测试记录永久保留、随时对比)*
4. **Git Commit + Tag 推送 GitHub**：将代码与更新后的全量档案一并提交并打上版本 Tag 推送至 GitHub 远端仓库。

---

## 六、 后续分阶段开发路线图（从 `v0.1.0` 迈向 `v1.0.0`）

* ✅ **Phase 0（`v0.1.0` — 已完成）**：D 盘全套工具链与 Python 3.12 环境搭建、Gemini 4 客户端与模型守卫、五角色初版提示词体系、有状态 Python/DuckDB AST 安全代码沙箱、瑞幸式单店 UE 与 SSSG 量价拆解基线模块、5 项基础自动化测试（100% 通过）、GitHub 公开库创建及首版活文档归档。
* 🔜 **Phase 1（`v0.2.0`）**：接入 Gemini 4 Code-Act 自动写代码与报错自愈循环（Self-Healing Loop），构建**瑞幸式连锁咖啡模拟经营全套仿真数据集**（门店档案表、百万级订单明细表、优惠券核销表、商品 BOM 成本表）及自动数据体检清洗智能体。
* 🔜 **Phase 2（`v0.3.0` ~ `v0.4.0`）**：开发连锁新零售深度分析技能包——加密开店分流评估、同期群复购留存（Cohort）、RFM 会员分层、9.9 元券价格弹性与 A/B Test 显著性检验、门店销量时间序列/LightGBM 预测及 Critic 质检审计闭环。
* 🔜 **Phase 3（`v0.5.0`）**：打通 Market Researcher 外部情报智能体（Tavily 联网深度搜索 + AkShare/yfinance 瑞幸/星巴克/蜜雪冰城等公开财报与社零数据自动拉取对标）。
* 🔜 **Phase 4（`v0.6.0` ~ `v0.8.0`）**：基于 LangGraph 串联五大智能体完整状态图，上线咨询级金字塔报告引擎（自动生成 Plotly 交互式瀑布图/留存热力图/门店象限图，一键导出 HTML 看板、高清 PDF、PPTX 及带公式的 Excel 单店财务测算底稿）。
* 🔜 **Phase 5（`v0.9.0` ~ `v1.0.0`）**：上线 Streamlit / FastAPI 可视化商业分析工作台 UI，完成 30+ 综合商业案例基准压测，在 GitHub 发布 `v1.0.0` 正式版。
