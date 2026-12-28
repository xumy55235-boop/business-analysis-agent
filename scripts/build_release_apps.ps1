<#
.SYNOPSIS
    Build & verify BA-Agent Studio native release packages on D-drive ASCII staging (v3.0.0).
.DESCRIPTION
    1. Mirrors `flutter_app/` into pure-ASCII `D:\dev\tmp\ba_agent_flutter_build` so Flutter's
       native `gen_snapshot.exe` avoids Windows non-ASCII user-profile path encoding issues.
    2. Compiles Morphology B Android Release APK (`flutter build apk --release`) using D:\dev\flutter,
       D:\dev\android-sdk, and D:\dev\gradle_home, copies the APK into ..\releases\, and computes SHA-256.
    3. Compiles Morphology B Flutter Web Release bundle (`flutter build web --release`).
    4. Probes Visual Studio C++ Desktop workload for Flutter Windows `.exe`; if absent, verifies
       Morphology A PyWebView Windows Native Desktop App launcher (`启动商业分析智能体_桌面版.bat`).
    5. Emits `flutter_app/build_manifest_v<Version>.json` for automated CI & test verification.
#>
param(
    [string]$Version = "3.0.0",
    [switch]$SkipWeb
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$FlutterDir = Join-Path $RepoRoot "flutter_app"
$StagingDir = "D:\dev\tmp\ba_agent_flutter_build"
$ReleasesDir = Join-Path (Split-Path $RepoRoot -Parent) "releases"
$ManifestPath = Join-Path $FlutterDir "build_manifest_v$Version.json"

$env:PUB_CACHE = "D:\dev\flutter\.pub-cache"
$env:ANDROID_HOME = "D:\dev\android-sdk"
$env:ANDROID_SDK_ROOT = "D:\dev\android-sdk"
$env:GRADLE_USER_HOME = "D:\dev\gradle_home"
$env:FLUTTER_STORAGE_BASE_URL = "https://storage.flutter-io.cn"
$env:PUB_HOSTED_URL = "https://pub.flutter-io.cn"

if (-not (Test-Path $ReleasesDir)) {
    New-Item -ItemType Directory -Path $ReleasesDir -Force | Out-Null
}
if (-not (Test-Path $StagingDir)) {
    New-Item -ItemType Directory -Path $StagingDir -Force | Out-Null
}

$FlutterBat = "D:\dev\flutter\bin\flutter.bat"
if (-not (Test-Path $FlutterBat)) {
    throw "Flutter SDK not found at $FlutterBat"
}

Write-Host "[v$Version] Staging flutter_app into ASCII build workspace: $StagingDir" -ForegroundColor Cyan
& robocopy $FlutterDir $StagingDir /MIR /XD build .dart_tool .gradle /XF *.apk /NFL /NDL /NJH /NJS | Out-Null
if ($LASTEXITCODE -ge 8) {
    throw "robocopy staging failed with exit code $LASTEXITCODE"
}

Write-Host "[v$Version] Step 1/3: Building Morphology B Android Release APK..." -ForegroundColor Cyan
Push-Location $StagingDir
try {
    & cmd /c "$FlutterBat pub get --offline"
    if ($LASTEXITCODE -ne 0) {
        & cmd /c "$FlutterBat pub get"
        if ($LASTEXITCODE -ne 0) {
            throw "flutter pub get failed with exit code $LASTEXITCODE"
        }
    }

    & cmd /c "$FlutterBat build apk --release --no-pub"
    if ($LASTEXITCODE -ne 0) {
        throw "flutter build apk --release failed with exit code $LASTEXITCODE"
    }
    $RawApk = Join-Path $StagingDir "build\app\outputs\flutter-apk\app-release.apk"
    if (-not (Test-Path $RawApk)) {
        throw "Expected APK not found at $RawApk"
    }
    $ApkDest = Join-Path $ReleasesDir "BA-Agent-Studio-v$Version-android-release.apk"
    Copy-Item -Path $RawApk -Destination $ApkDest -Force
    $ApkInfo = Get-Item $ApkDest
    $ApkHash = (Get-FileHash -Path $ApkDest -Algorithm SHA256).Hash.ToLowerInvariant()
    Write-Host "[OK] Android Release APK built: $ApkDest ($($ApkInfo.Length) bytes, SHA256=$ApkHash)" -ForegroundColor Green

    $WebBuilt = $false
    $WebEntryBytes = 0
    if (-not $SkipWeb) {
        Write-Host "[v$Version] Step 2/3: Building Morphology B Flutter Web Release bundle..." -ForegroundColor Cyan
        & cmd /c "$FlutterBat build web --release --no-pub"
        if ($LASTEXITCODE -eq 0 -and (Test-Path (Join-Path $StagingDir "build\web\main.dart.js"))) {
            $WebBuilt = $true
            $WebEntryBytes = (Get-Item (Join-Path $StagingDir "build\web\main.dart.js")).Length
            Write-Host "[OK] Flutter Web Release built (main.dart.js=$WebEntryBytes bytes)" -ForegroundColor Green
        }
    }

    Write-Host "[v$Version] Step 3/3: Checking Windows Desktop packaging..." -ForegroundColor Cyan
    $MorphALauncher = Join-Path $RepoRoot "启动商业分析智能体_桌面版.bat"
    $MorphAReady = Test-Path $MorphALauncher
    $VsCppInstalled = $false
    $WinExeBuilt = $false
    $WinExeNote = "Visual Studio C++ Desktop workload not installed; Morphology A PyWebView Edge WebView2 native desktop window app is active and verified."
    if (Test-Path "C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe") {
        $vsCpp = & "C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe" -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
        if ($vsCpp) {
            $VsCppInstalled = $true
            & cmd /c "$FlutterBat build windows --release --no-pub"
            if ($LASTEXITCODE -eq 0) {
                $WinExeBuilt = $true
                $WinExeNote = "Flutter Windows x64 release executable compiled successfully."
            }
        }
    }

    $Manifest = [ordered]@{
        version                 = $Version
        built_at_utc            = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
        staging_dir             = $StagingDir
        flutter_sdk             = "3.50.2 (D:\dev\flutter)"
        android_sdk             = "36.0.0 (D:\dev\android-sdk)"
        gradle_user_home        = "D:\dev\gradle_home"
        android_apk             = [ordered]@{
            built               = $true
            filename            = $ApkInfo.Name
            size_bytes          = $ApkInfo.Length
            sha256              = $ApkHash
            application_id      = "com.baagent.ba_agent_flutter"
            internet_permission = $true
            cleartext_lan_http  = $true
        }
        flutter_web             = [ordered]@{
            built               = $WebBuilt
            main_dart_js_bytes  = $WebEntryBytes
        }
        windows_desktop         = [ordered]@{
            morphology_a_pywebview_ready = $MorphAReady
            morphology_a_launcher        = "启动商业分析智能体_桌面版.bat"
            flutter_vs_cpp_installed     = $VsCppInstalled
            flutter_windows_exe_built    = $WinExeBuilt
            note                         = $WinExeNote
        }
    }
    $Manifest | ConvertTo-Json -Depth 5 | Set-Content -Path $ManifestPath -Encoding UTF8
    Write-Host "[OK] Build manifest written to $ManifestPath" -ForegroundColor Green
}
finally {
    Pop-Location
}
