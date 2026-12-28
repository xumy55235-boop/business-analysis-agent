param(
    [string]$Version = "v3.4.0",
    [string]$Summary = "【校准评测台与企业级容错加固】(v3.4.0)：上线gemini-decision-1/2四维自动化校准评测台（数值勾稽/因果严谨/行动可执行/Zero-PII硬阻断）；实测1,000,000行DuckDB列式聚合亚秒级闭环；全面升级上传网关支持GBK/GB18030/UTF-8-SIG乱码分号货币CSV及合并单元格多级表头复杂Excel无损拍平"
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
