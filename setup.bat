@echo off
setlocal enabledelayedexpansion

title Setup - Student Placement Prediction System

cd /d "%~dp0"
set "PROJECT_ROOT=%~dp0"
if "%PROJECT_ROOT:~-1%"=="\" set "PROJECT_ROOT=%PROJECT_ROOT:~0,-1%"
set "PYTHONPATH=%PROJECT_ROOT%\backend"

echo ==========================================================
echo   Student Placement Prediction System — Setup Utility     
echo ==========================================================
echo.

:: 1. Locate System Python
set "SYS_PYTHON="
where python >nul 2>&1
if %errorlevel% equ 0 (
    set "SYS_PYTHON=python"
) else (
    where py >nul 2>&1
    if !errorlevel! equ 0 (
        set "SYS_PYTHON=py -3"
    )
)

if "%SYS_PYTHON%"=="" (
    echo [ERROR] Python is not installed or not in system PATH.
    echo.
    echo Please install Python 3.10 or higher from:
    echo   https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Make sure to check "Add python.exe to PATH" during installation.
    echo.
    pause
    exit /b 1
)

:: Verify Python Version is >= 3.10
%SYS_PYTHON% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Incompatible Python version detected.
    echo Python 3.10 or higher is required.
    %SYS_PYTHON% --version
    echo.
    pause
    exit /b 1
)

:: 2. Check Node.js and npm
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in system PATH.
    echo.
    echo Please install Node.js v18 or higher from:
    echo   https://nodejs.org/
    echo.
    pause
    exit /b 1
)

where npm >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] npm is not installed or not in system PATH.
    echo.
    echo Please install Node.js which includes npm from:
    echo   https://nodejs.org/
    echo.
    pause
    exit /b 1
)

:: 3. Setup Python Virtual Environment
set "VENV_DIR=%~dp0backend\venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"

if not exist "%VENV_PY%" (
    echo [*] Creating Python virtual environment in backend\venv...
    %SYS_PYTHON% -m venv "%VENV_DIR%"
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create Python virtual environment.
        pause
        exit /b 1
    )
    echo [+] Virtual environment created successfully.
) else (
    echo [+] Existing Python virtual environment verified: %VENV_DIR%
)

:: 4. Install / Verify Python Dependencies
echo [*] Checking and installing backend dependencies...
"%VENV_PY%" -m pip install --upgrade pip >nul 2>&1
"%VENV_PY%" -m pip install -r "%~dp0backend\requirements.txt"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend dependencies from backend\requirements.txt.
    pause
    exit /b 1
)
echo [+] Backend dependencies are installed and up to date.

:: 5. Install / Verify Frontend Dependencies
set "NODE_MODULES=%~dp0frontend\node_modules"
if not exist "%NODE_MODULES%" (
    echo [*] Installing frontend dependencies...
    cd /d "%~dp0frontend"
    call npm ci 2>nul
    if !errorlevel! neq 0 (
        echo [*] Falling back to npm install...
        call npm install --legacy-peer-deps
    )
    cd /d "%~dp0"
    if not exist "%NODE_MODULES%" (
        echo [ERROR] Failed to install frontend npm dependencies.
        pause
        exit /b 1
    )
    echo [+] Frontend dependencies installed successfully.
) else (
    echo [+] Frontend node_modules directory verified.
)

:: 6. Setup Local Environment File
if not exist "%~dp0backend\.env" (
    echo [*] Generating local development configuration backend\.env...
    copy "%~dp0backend\.env.example" "%~dp0backend\.env" >nul
    "%VENV_PY%" -c "import secrets; key=secrets.token_hex(32); lines=open('backend/.env').read().replace('CHANGE_THIS_TO_A_SECURE_RANDOM_KEY_IN_PHASE_2', key).replace('changeme', key); open('backend/.env','w').write(lines)"
    echo [+] Local backend\.env configuration created with secure key.
) else (
    echo [+] Existing backend\.env configuration preserved.
)

:: 7. Run Database Migrations
echo [*] Applying database schema migrations via Alembic...
cd /d "%~dp0backend"
"%VENV_PY%" -m alembic upgrade head
if %errorlevel% neq 0 (
    echo [ERROR] Database migration failed. Review error output above.
    cd /d "%~dp0"
    pause
    exit /b 1
)
cd /d "%~dp0"
echo [+] Database schema is up to date.

:: 8. Run Environment Diagnostics
echo.
"%VENV_PY%" "%~dp0backend\scripts\check_environment.py"
if %errorlevel% neq 0 (
    echo [ERROR] Environment diagnostics reported issues.
    pause
    exit /b 1
)

echo.
echo ==========================================================
echo   [SUCCESS] Setup completed successfully!                 
echo   You can now launch the application by running run.bat   
echo ==========================================================
echo.
pause
exit /b 0
