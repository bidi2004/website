@echo off
setlocal

cd /d "%~dp0"
title Coldchain First Setup

echo ================================================
echo Coldchain first-time setup
echo ================================================
echo.

if exist "venv\Scripts\python.exe" (
    echo Existing venv found. Skip virtual environment creation.
) else (
    where py >nul 2>nul
    if not errorlevel 1 (
        set "PYTHON_BOOT=py -3"
    ) else (
        set "PYTHON_BOOT=python"
    )

    echo [1/5] Creating virtual environment...
    %PYTHON_BOOT% -m venv venv
    if errorlevel 1 (
        echo.
        echo Failed to create venv. Please install Python 3.12 or newer and retry.
        pause
        exit /b 1
    )
)

set "PYTHON=venv\Scripts\python.exe"

echo.
echo [2/5] Upgrading pip...
"%PYTHON%" -m pip install --upgrade pip
if errorlevel 1 (
    echo.
    echo pip upgrade failed.
    pause
    exit /b 1
)

echo.
echo [3/5] Installing project requirements...
"%PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Dependency installation failed. Check network or Python version.
    pause
    exit /b 1
)

echo.
echo [4/5] Applying database migrations...
"%PYTHON%" manage.py migrate --noinput
if errorlevel 1 (
    echo.
    echo Database migration failed.
    pause
    exit /b 1
)

echo.
echo [5/5] Preparing demo accounts and checking project...
"%PYTHON%" manage.py setup_demo_permissions
if errorlevel 1 (
    echo.
    echo Demo account initialization failed.
    pause
    exit /b 1
)

"%PYTHON%" manage.py check
if errorlevel 1 (
    echo.
    echo Django check failed.
    pause
    exit /b 1
)

echo.
echo Setup completed.
echo You can now run: start_demo.bat or double-click the Chinese startup script.
echo.
pause

