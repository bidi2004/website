@echo off
setlocal

cd /d "%~dp0"
title Coldchain Demo Server

echo ================================================
echo Coldchain Transportation Management System
echo Demo startup script
echo ================================================
echo.

if exist "venv\Scripts\python.exe" (
    set "PYTHON=venv\Scripts\python.exe"
) else (
    echo Local venv was not found.
    echo If this is a new computer, run first_setup.bat or ???????????bat first.
    echo.
    pause
    exit /b 1
)

echo [1/4] Python runtime: %PYTHON%
"%PYTHON%" --version
if errorlevel 1 (
    echo.
    echo Python is not available. Please check venv or local Python installation.
    pause
    exit /b 1
)

echo.
echo [2/4] Checking Django project...
"%PYTHON%" manage.py check
if errorlevel 1 (
    echo.
    echo Django check failed. See the error above.
    pause
    exit /b 1
)

echo.
echo [3/4] Applying migrations and preparing demo accounts...
"%PYTHON%" manage.py migrate --noinput
if errorlevel 1 (
    echo.
    echo Database migration failed. See the error above.
    pause
    exit /b 1
)

"%PYTHON%" manage.py setup_demo_permissions
if errorlevel 1 (
    echo.
    echo Demo account initialization failed. See the error above.
    pause
    exit /b 1
)

echo.
echo [4/4] Starting server...
echo.
echo URL: http://127.0.0.1:8000/
echo.
echo Demo accounts:
echo   admin       / admin123
echo   dispatcher1 / dispatcher123
echo   driver1     / driver123
echo   customer1   / customer123
echo.
echo Press Ctrl+C in this window to stop the server.
echo ================================================
echo.

start "" "http://127.0.0.1:8000/"
"%PYTHON%" manage.py runserver 127.0.0.1:8000

pause

