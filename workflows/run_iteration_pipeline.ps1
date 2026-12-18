param(
    [string]$Version = "v0.8.0",
    [string]$Summary = "第1周第5版迭代(v0.8.0)：上线双模式Tavily联网情报与公开财报同行对标网关、支持MD/TXT/DOCX/PDF的中英双语Hybrid RAG(Okapi BM25+TF-IDF+RRF)、TAM/SAM/SOM市场空间测算及强制URL/#chunk-出处锚定审计引擎"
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
