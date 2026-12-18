param(
    [string]$Version = "v1.2.0",
    [string]$Summary = "第一周收官版(v1.2.0)：上线企业级YAML标准指标口径语义层(SemanticMetricLayer，15项跨行业口径+DAG校验+DuckDB安全编译+护栏检测)与有状态多轮What-If反事实沙盘推演引擎(StatefulWhatIfSession，支持中英文自然语言解析、价格弹性联动、精确利润桥闭环、多轮累计叠加/撤回/分支对比/重置及单因素龙卷风敏感性)"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VenvPython = "D:\dev\venvs\business-analysis-agent\Scripts\python.exe"
$VenvRuff = "D:\dev\venvs\business-analysis-agent\Scripts\ruff.exe"

Set-Location $ProjectRoot

Write-Host "=== [Step 1/4] Static Code Quality & Lint Check (Ruff) ==="
& $VenvRuff check src tests scripts
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== [Step 2/4] Modular Pytest Suite Execution ==="
& $VenvPython -m pytest -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== [Step 3/4] Build Two-File Deliverable (.py Source+Prompts & .docx Word Tests+Records) ==="
& $VenvPython scripts/build_iteration_bundle.py --version $Version --summary $Summary
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== [Step 4/4] External Isolated Run Verification of source_and_prompts_$Version.py ==="
$PyBundle = Join-Path $ProjectRoot "iterations\$Version\source_and_prompts_$Version.py"
$IsolatedDir = Join-Path ([System.IO.Path]::GetTempPath()) "ba_agent_isolated_direct_run_verify"
if (Test-Path $IsolatedDir) { Remove-Item $IsolatedDir -Recurse -Force }
New-Item -ItemType Directory -Path $IsolatedDir -Force | Out-Null
Copy-Item $PyBundle -Destination $IsolatedDir -Force
Push-Location $IsolatedDir
try {
    & $VenvPython (Join-Path $IsolatedDir "source_and_prompts_$Version.py")
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}
