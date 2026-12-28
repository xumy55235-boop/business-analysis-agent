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

## 2. 每次迭代严格“双文件”交付与双位置工作流规范

- **[iterations/](iterations/)（每次迭代严格拆分为 2 个独立文件）**：
  1. `iterations/<version>/source_and_prompts_<version>.py`：**【文件 1：源代码 + 提示词合一 Python 文件】**——与仓库 `src/ba_agent/` 及 `prompts/*.yaml` 保持 100% 同步一致，不混入测试代码，剔除本地包路径依赖，单独取出来放到任意装有基础依赖的 Python 3.11+ 环境即可直接运行（`python source_and_prompts_<version>.py`）。
  2. `iterations/<version>/test_cases_and_records_<version>.docx`：**【文件 2：测试用例 + 测试记录 Word 文档】**——原生 `.docx` Word 文件，完整收录当版测试用例清单、可复制测试代码、实测执行记录日志以及**数据来源、规模、获取方式与 Zero-PII 隐私脱敏合规审计表**。
- **[workflows/](workflows/)（双位置持久化的工作流文件）**：
  - 仓库内：`workflows/business_analysis_workflow.yaml`、`workflows/run_iteration_pipeline.ps1`、`workflows/github_ci_workflow.yml`；
  - 外层 `Gemini/` 目录独立同步文件：`../商业分析智能体_工作流文件.yaml`。
- **[docs/ITERATION_AND_TEST_ARCHIVE.md](docs/ITERATION_AND_TEST_ARCHIVE.md)**：**《可不断更新的版本演进总索引档案》**。

---

## 3. 数据来源披露与隐私合规红线（Zero-PII Redline）

- **严禁未脱敏隐私数据**：仓库与测试集严禁使用、存储或上传任何含真实姓名、手机号、身份证号、邮箱、银行卡号、详细地址等未脱敏个人隐私数据或企业非公开机密。
- **代码级强制拦截**：内置 `scan_dataframe_for_pii()` 隐私扫描守卫，检测到明文敏感信息立即抛出 `PIIComplianceError` 阻断运行。
- **三要素强制披露**：每次迭代必须在 Word 测试档案 `iterations/<version>/test_cases_and_records_<version>.docx` 与总档案中完整披露所用数据的 **来源类别、精确规模（行数×列数/时间跨度/内存体积）与可复现获取/生成方式**。

---

## 4. 快速运行方式

```powershell
# 方式一：将单文件取出在任意目录直接运行（源码 + 提示词合一即拷即跑）
D:\dev\venvs\business-analysis-agent\Scripts\python.exe iterations\v3.2.0\source_and_prompts_v3.2.0.py

# 方式二：双击启动【形态 A】Windows 独立原生桌面窗口 App（PyWebView + 内嵌 FastAPI）
.\启动商业分析智能体_桌面版.bat

# 方式三：一键打包【形态 B】Android Release APK 与 Flutter Web 发布包（D 盘工具链）
powershell -ExecutionPolicy Bypass -File scripts\build_release_apps.ps1 -Version 3.2.0

# 方式四：运行完整迭代工作流流水线（Ruff + Pytest + Flutter校验 + 双文件生成 + 隔离直跑验证）
powershell -ExecutionPolicy Bypass -File workflows\run_iteration_pipeline.ps1 -Version v3.2.0
```
