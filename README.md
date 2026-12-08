# Business Analysis Agent (`business-analysis-agent`)

> **基于代码执行（Code-Act）与 Google Gemini 4 的跨行业综合性商业分析多智能体系统**  
> **四大工程保障**：跨行业五大矩阵覆盖 · 每次迭代单文件“即拷即跑” · 全套工作流持久化 · 数据血缘透明与严禁未脱敏隐私数据（Zero-PII Redline）

---

## 1. 聚焦业务场景：五大跨行业商业分析矩阵

1. **连锁新零售、餐饮与大消费（Chain Retail, F&B & FMCG — 如瑞幸咖啡、连锁商超、快消品牌）**
   - 单店经济模型（Store UE：日单量/杯量、吊牌价 vs 券后实收 ASP、COGS、租金人工、盈亏平衡点与 Capex 回本周期）；
   - 同店销售增长率（锁定成熟门店的 SSSG 量价拆解）、加密开店分流评估（Cannibalization）、门店级需求预测。
2. **平台电商、全渠道增长与 DTC 品牌（E-Commerce & Omnichannel Growth）**
   - 多渠道投流归因与转化漏斗（CTR / CVR / CPA）、毛 GMV ROAS vs **剔除高退货率后的净实收 ROAS** 与净边际贡献利润、RFM 会员分层与营销 A/B Test。
3. **互联网、SaaS 软件与订阅经济（SaaS, TMT & Subscription）**
   - ARR / MRR 经常性收入瀑布拆解（New + Expansion - Contraction - Churn）、NDR（净收入留存率）与 GDR（毛留存率）、Rule of 40、SaaS Magic Number。
4. **制造业、供应链与 ToB 企业经营（Manufacturing, Supply Chain & B2B）**
   - 量本利分析（CVP 盈亏平衡产量、安全边际率）、标准成本差异拆解、营运资金现金转换周期（`CCC = DIO + DSO - DPO`）。
5. **企业战略投研、财务三表尽调与赛道估值（Corporate Finance & Strategy）**
   - 财务三表勾稽与杜邦拆解、DCF / Gordon 永续终值 / NPV 估值建模、TAM/SAM/SOM 市场空间测算与公开财报竞品对标。

---

## 2. 每次迭代独立“即拷即跑”单文件与工作流目录

- **[iterations/](iterations/)（历次版本独立封存目录，无需依赖工程目录结构即可直接复制运行）**：
  - `iterations/<version>/standalone_all_in_one_<version>.py`：**单文件完整可运行包**（内嵌当版五角色提示词 + 全部核心源码 + 合规合成测试数据生成器 + 11 项自动化测试用例自检入口）。**只需将该单个 `.py` 文件复制到任意装有基础依赖的 Python 3.11+ 环境直接运行，即可一键复现全部功能与测试结果**。
  - `iterations/<version>/source_code_<version>.py`：当版纯核心功能源码独立单文件。
  - `iterations/<version>/test_cases_<version>.py`：当版独立测试用例单文件。
  - `iterations/<version>/test_record_<version>.md`：当版独立测试记录与**数据来源、规模、获取方式及 Zero-PII 隐私脱敏合规审计表**。
- **[workflows/](workflows/)（持久化的工作流文件目录）**：
  - `workflows/agent_dag_workflow_<version>.yaml` / `.json`：多智能体状态机与模型路由工作流定义。
  - `workflows/run_iteration_pipeline.ps1`：一键执行代码规范检查、Pytest、单文件打包、异地直跑验证与活文档归档的自动化工作流脚本。
  - `workflows/github_ci_workflow.yml`：GitHub Actions CI 工作流配置模板。
- **[docs/ITERATION_AND_TEST_ARCHIVE.md](docs/ITERATION_AND_TEST_ARCHIVE.md)**：**《可不断更新的版本演进、提示词/源码与测试全量档案》**。

---

## 3. 数据来源披露与隐私合规红线（Zero-PII Redline）

- **严禁未脱敏隐私数据**：仓库与测试集严禁使用、存储或上传任何含真实姓名、手机号、身份证号、邮箱、银行卡号、详细地址等未脱敏个人隐私数据或企业非公开机密。
- **代码级强制拦截**：内置 `scan_dataframe_for_pii()` 隐私扫描守卫，检测到明文敏感信息立即抛出 `PIIComplianceError` 阻断运行。
- **三要素强制披露**：每次迭代必须在 `iterations/<version>/test_record_<version>.md` 与总档案中完整披露所用数据的 **来源类别、精确规模（行数×列数/时间跨度/内存体积）与可复现获取/生成方式**。

---

## 4. 快速运行方式

```powershell
# 方式一：任意目录直接运行独立单文件（即拷即跑验证）
D:\dev\venvs\business-analysis-agent\Scripts\python.exe iterations\v0.1.1\standalone_all_in_one_v0.1.1.py

# 方式二：运行完整迭代工作流流水线（Ruff + Pytest + 单文件打包 + 活文档同步）
powershell -ExecutionPolicy Bypass -File workflows\run_iteration_pipeline.ps1 -Version v0.1.1
```
