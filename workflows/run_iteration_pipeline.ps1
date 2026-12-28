param(
    [string]$Version = "v3.2.0",
    [string]$Summary = "【多模态视觉与语音BI】(v3.2.0)：上线Gemini 4多模态财报/图表截图结构化识读+Python沙箱财务复算与Zero-PII视觉拦截引擎；上线Gemini Transcribe 1语音BI提问术语校准与Gemini 3.8 Flash TTS高管音频简报WAV合成，并在形态A与形态B双端同步集成"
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
