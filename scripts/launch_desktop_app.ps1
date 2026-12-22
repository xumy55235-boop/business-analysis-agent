param(
    [switch]$DryRun,
    [switch]$BrowserMode,
    [switch]$DevTools,
    [int]$Port = 0,
    [string]$WorkspaceDir = "D:\dev\ba_agent_workspace"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VenvPython = "D:\dev\venvs\business-analysis-agent\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Error "未找到 D 盘 Python 虚拟环境：$VenvPython"
    exit 1
}

$env:PYTHONPATH = Join-Path $ProjectRoot "src"
$PlaywrightDir = "D:\dev\tools\ms-playwright"
if (Test-Path $PlaywrightDir) {
    $env:PLAYWRIGHT_BROWSERS_PATH = $PlaywrightDir
}

$ArgsList = @("-m", "ba_agent.desktop", "--port", "$Port", "--workspace", "$WorkspaceDir")
if ($DryRun) { $ArgsList += "--dry-run" }
if ($BrowserMode) { $ArgsList += "--browser-fallback" }
if ($DevTools) { $ArgsList += "--devtools" }

Set-Location $ProjectRoot
& $VenvPython @ArgsList
exit $LASTEXITCODE
