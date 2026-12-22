param(
    [string]$Version = "v2.4.0",
    [string]$Summary = "第二周收官版(v2.4.0)【形态A桌面封装完成】：上线基于PyWebView(Edge WebView2)的Windows独立原生桌面窗口App，内嵌自动空闲端口FastAPI服务线程、原生文件保存桥接(DesktopBridgeAPI)、关闭窗口安全回收后台进程与双击一键桌面启动器(.bat/.ps1)，形态A(桌面+Web双栖工作台)圆满闭环"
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
