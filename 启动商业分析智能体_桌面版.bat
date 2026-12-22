@echo off
chcp 65001 >nul
title BA-Agent Studio (v2.4.0) — 综合性商业分析智能体桌面版
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\launch_desktop_app.ps1" %*
if errorlevel 1 (
    echo.
    echo [错误] 桌面应用启动失败，请检查 D:\dev\venvs\business-analysis-agent 环境。
    pause
)
