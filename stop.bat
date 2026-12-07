@echo off
setlocal enabledelayedexpansion

title Stop Student Placement Prediction System

cd /d "%~dp0"

echo ==========================================================
echo   Stopping Student Placement Prediction System Services   
echo ==========================================================
echo.

set "VENV_PY=%~dp0backend\venv\Scripts\python.exe"

if exist "%VENV_PY%" (
    "%VENV_PY%" "%~dp0backend\scripts\stop_services.py"
    goto :done
)

where python >nul 2>&1
if %errorlevel% equ 0 (
    python "%~dp0backend\scripts\stop_services.py"
    goto :done
)

:: Fallback if Python executable is completely inaccessible:
if exist "%~dp0.launcher.pids" (
    powershell -NoProfile -Command ^
        "$json = Get-Content -Raw '%~dp0.launcher.pids' | ConvertFrom-Json; ^
        if ($json.backend_pid) { Stop-Process -Id $json.backend_pid -Force -ErrorAction SilentlyContinue }; ^
        if ($json.frontend_pid) { Stop-Process -Id $json.frontend_pid -Force -ErrorAction SilentlyContinue }; ^
        Remove-Item -Force '%~dp0.launcher.pids' -ErrorAction SilentlyContinue; ^
        Write-Host '[SUCCESS] Services stopped via fallback process monitor.'"
) else (
    echo [*] No running launcher services detected.
)

:done
echo.
ping -n 3 127.0.0.1 >nul 2>&1
exit /b 0
