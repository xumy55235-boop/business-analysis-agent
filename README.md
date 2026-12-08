# Business Analysis Agent (`business-analysis-agent`)

> **基于代码执行（Code-Act）与 Google Gemini 4 的综合性商业分析多智能体系统**  
> **核心行业范式**：通用企业商业分析 + **连锁新零售/现制饮品标杆场景（如瑞幸咖啡 Luckin Coffee 模式）**

---

## 1. 项目简介

本项目通过 **有状态 Python / DuckDB 代码执行沙箱 + 多智能体协同质检（Lead Planner / Code-Act Analyst / Market Researcher / Critic Auditor / Report Synthesizer）**，彻底消除传统大模型商业分析中的“算术幻觉”与“空泛结论”。

### 重点强化的商业分析领域（以瑞幸咖啡等高频连锁新零售企业为标杆）
1. **门店经营与单店经济模型（Store Unit Economics & SSSG）**
   - 直营 vs 联营（加盟）门店损益表（P&L）拆解：日均杯量、杯单价（ASP）、原料成本（COGS）、租金占收比、人工效能、单店现金流回本周期；
   - 同店销售增长率（SSSG）多维归因（量价拆解、店龄分层、商圈等级对比）与高密度开店分流效应（Cannibalization）量化评估。
2. **高频消费用户增长、私域运营与价格/优惠券弹性（Growth, Cohort & Coupon ROI）**
   - 月均交易客户数（MTUs）漏斗拆解、首单拉新与 N 日/月同期群留存矩阵（Cohort Retention）；
   - RFM 与沉睡预警分层、9.9 元/优惠券核销补贴 ROI 与价格弹性测算、营销活动 A/B 实验统计显著性检验。
3. **爆品研发连带分析与门店级需求预测（Product Mix & Demand Forecasting）**
   - 新品（如现制爆款饮品）上新首周表现、购物篮连带率、长尾 SKU 淘汰矩阵；
   - 融合季节性、星期效应、天气与促销因子的门店销量与原料库存需求预测（SARIMAX / LightGBM + SHAP 归因）。
4. **上市公司财报三表勾稽与赛道竞品情报（Corporate Financials & Competitive Intel）**
   - 自动拉取公开财报与宏观社零数据（AkShare / yfinance）+ 深度联网检索（Tavily）；
   - 对标同行（如瑞幸 vs 星巴克中国 / 库迪 / 蜜雪冰城 / 霸王茶姬）的门店扩张节奏、毛利率结构与 TAM/SAM/SOM 市场空间测算。

---

## 2. 环境与目录架构（全运行环境挂载于 D 盘）

- **主力模型引擎**：Google Gemini (`google-genai >= 3.5.0`，默认支持 `gemini-4-carbon` / `gemini-4-argon` / `gemini-4-hydrogen` / `gemini-decision-1`)
- **D 盘工具链路径**：
  - `D:\dev\tools\gh\bin\gh.exe`：GitHub CLI
  - `D:\dev\tools\uv\bin\uv.exe`：`uv` 包与虚拟环境管理器（缓存与 Python 3.12 运行时均位于 `D:\dev\tools\uv`）
  - `D:\dev\venvs\business-analysis-agent`：项目独立 Python 3.12 虚拟环境
  - `D:\dev\tools\ms-playwright`：Playwright Chromium 渲染内核
  - `D:\dev\tools\pandoc\bin\pandoc.exe`：跨格式报告转换引擎

### 核心文档索引
- [docs/ITERATION_AND_TEST_ARCHIVE.md](docs/ITERATION_AND_TEST_ARCHIVE.md)：**《可不断更新的版本演进、提示词/源码与测试全量档案》**（每一版迭代强制同步更新）

---

## 3. 快速运行测试与版本归档

```powershell
# 指向 D 盘独立虚拟环境运行全量自动化测试
$env:UV_PROJECT_ENVIRONMENT = "D:\dev\venvs\business-analysis-agent"
uv run pytest -v

# 运行版本演进与测试档案校验/同步脚本
uv run python scripts/update_archive.py --verify
```
