@echo off
setlocal enabledelayedexpansion

title Student Placement Prediction System

:: 1. Reliable Project Root Discovery
cd /d "%~dp0"
set "PROJECT_ROOT=%~dp0"
if "%PROJECT_ROOT:~-1%"=="\" set "PROJECT_ROOT=%PROJECT_ROOT:~0,-1%"
set "PYTHONPATH=%PROJECT_ROOT%\backend"

echo ===================================================================
echo       Student Placement Prediction System — Production Launcher     
echo ===================================================================
echo [INFO] Project directory: "%PROJECT_ROOT%"
echo.

:: 2. Locate / Verify System Python
set "VENV_DIR=%PROJECT_ROOT%\backend\venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"

if exist "%VENV_PY%" (
    "%VENV_PY%" --version >nul 2>&1
    if !errorlevel! equ 0 (
        goto :venv_ready
    )
)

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
    echo CRITICAL: Ensure you check "Add python.exe to PATH" during installation.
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

:: 3. Create Virtual Environment If Missing
if not exist "%VENV_PY%" (
    echo [INFO] Creating Python virtual environment in backend\venv...
    %SYS_PYTHON% -m venv "%VENV_DIR%"
    if !errorlevel! neq 0 (
        echo [ERROR] Failed to create Python virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created successfully.
)

:venv_ready
echo [OK] Python runtime: 
"%VENV_PY%" --version

:: Check if an active instance is already running
if exist "%PROJECT_ROOT%\.launcher.pids" (
    "%VENV_PY%" -c "import sys, json, os, subprocess; d=json.load(open('.launcher.pids')); pid=d.get('backend_pid'); res=subprocess.run(['tasklist', '/FI', f'PID eq {pid}'], capture_output=True, text=True); sys.exit(0 if str(pid) in res.stdout else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        echo.
        echo [WARN] The application is already running!
        echo   Frontend URL: http://localhost:5173
        echo   Backend API:  http://127.0.0.1:8000
        echo.
        echo To restart, run stop.bat or terminate the existing launcher window.
        echo.
        pause
        exit /b 0
    ) else (
        del /f /q "%PROJECT_ROOT%\.launcher.pids" >nul 2>&1
    )
)

:: 4. Verify Node.js and npm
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

:: 5. Verify & Install Python Dependencies
"%VENV_PY%" -c "import fastapi, uvicorn, sqlalchemy, alembic, argon2, pydantic, sklearn, xgboost, shap, joblib, pandas, numpy" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing / updating Python dependencies from backend\requirements.txt...
    "%VENV_PY%" -m pip install --upgrade pip >nul 2>&1
    "%VENV_PY%" -m pip install -r "%PROJECT_ROOT%\backend\requirements.txt"
    if !errorlevel! neq 0 (
        echo [ERROR] Failed to install backend dependencies.
        pause
        exit /b 1
    )
    echo [OK] Python dependencies verified.
) else (
    echo [OK] Python dependencies verified.
)

:: 6. Verify & Install Frontend Dependencies
set "NODE_MODULES=%PROJECT_ROOT%\frontend\node_modules"
if not exist "%NODE_MODULES%" (
    echo [INFO] Installing frontend dependencies...
    cd /d "%PROJECT_ROOT%\frontend"
    call npm ci 2>nul
    if !errorlevel! neq 0 (
        echo [INFO] Falling back to npm install...
        call npm install --legacy-peer-deps
    )
    cd /d "%PROJECT_ROOT%"
    if not exist "%NODE_MODULES%" (
        echo [ERROR] Failed to install frontend npm packages.
        pause
        exit /b 1
    )
    echo [OK] Frontend dependencies installed.
) else (
    echo [OK] Frontend packages verified.
)

:: 7. Environment File Setup
if not exist "%PROJECT_ROOT%\backend\.env" (
    echo [INFO] Initializing backend\.env from template...
    if exist "%PROJECT_ROOT%\backend\.env.example" (
        copy "%PROJECT_ROOT%\backend\.env.example" "%PROJECT_ROOT%\backend\.env" >nul
    ) else if exist "%PROJECT_ROOT%\.env.example" (
        copy "%PROJECT_ROOT%\.env.example" "%PROJECT_ROOT%\backend\.env" >nul
    )
    "%VENV_PY%" -c "import secrets; key=secrets.token_hex(32); p='backend/.env'; c=open(p).read().replace('CHANGE_THIS_TO_A_SECURE_RANDOM_KEY_IN_PHASE_2', key).replace('changeme', key); open(p,'w').write(c)"
    echo [OK] backend\.env configured with unique cryptographically random secret.
) else (
    echo [OK] backend\.env configuration detected.
)

:: 8. Apply Database Migrations (Alembic)
echo [INFO] Verifying SQLite database and migrations...
cd /d "%PROJECT_ROOT%\backend"
"%VENV_PY%" -m alembic upgrade head >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Database migration failed. Retrying with verbose output:
    "%VENV_PY%" -m alembic upgrade head
    cd /d "%PROJECT_ROOT%"
    pause
    exit /b 1
)
cd /d "%PROJECT_ROOT%"
echo [OK] Database schema up to date (Alembic head).

:: 9. Verify Trained Machine Learning Artifacts
echo [INFO] Verifying champion ML model artifacts...
"%VENV_PY%" -c "import sys; sys.path.insert(0, 'backend'); from app.services.model_loader import load_production_model; load_production_model()" >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] Production model not found or needs initialization. Training candidate model...
    cd /d "%PROJECT_ROOT%\backend"
    "%VENV_PY%" -m app.ml.train --dataset synthetic
    cd /d "%PROJECT_ROOT%"
    "%VENV_PY%" -c "import sys; sys.path.insert(0, 'backend'); from app.services.model_loader import load_production_model; load_production_model()" >nul 2>&1
    if !errorlevel! neq 0 (
        echo [ERROR] Could not load or generate production ML model artifacts.
        pause
        exit /b 1
    )
)
echo [OK] Active champion ML model and SHAP pipeline verified.
echo.

:: 10. Start Process Supervisor (FastAPI + Vite)
"%VENV_PY%" "%PROJECT_ROOT%\backend\scripts\runner.py"
set "RUNNER_EXIT=!errorlevel!"

if %RUNNER_EXIT% neq 0 (
    echo.
    echo [ERROR] Application exited unexpectedly with status code %RUNNER_EXIT%.
    pause
)

exit /b %RUNNER_EXIT%
