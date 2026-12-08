param(
    [string]$Version = "v0.1.1",
    [string]$Summary = "扩展五大跨行业分析矩阵、落地Zero-PII隐私扫描守卫、持久化工作流及独立即拷即跑单文件迭代包"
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

Write-Host "=== [Step 3/4] Build Standalone Copy-Paste Runnable Iteration Bundle & Provenance Report ==="
& $VenvPython scripts/build_iteration_bundle.py --version $Version --summary $Summary
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== [Step 4/4] Direct Standalone Execution Verification (Zero Package Path Coupling) ==="
$StandaloneFile = Join-Path $ProjectRoot "iterations\$Version\standalone_all_in_one_$Version.py"
$StandaloneTestsFile = Join-Path $ProjectRoot "iterations\$Version\test_cases_$Version.py"
Push-Location (Split-Path -Parent $ProjectRoot)
try {
    & $VenvPython $StandaloneFile
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $VenvPython $StandaloneTestsFile
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}
