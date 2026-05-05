@echo off
setlocal

cd /d "%~dp0"
title Coldchain Transfer Package

set "ZIP_NAME=coldchain_transfer_package.zip"
set "STAGE_DIR=%TEMP%\coldchain_transfer_stage"

echo ================================================
echo Building transfer package
echo ================================================
echo.

if exist "%STAGE_DIR%" rmdir /s /q "%STAGE_DIR%"
mkdir "%STAGE_DIR%"

robocopy "%CD%" "%STAGE_DIR%" /E /XD venv .git __pycache__ staticfiles media /XF "%ZIP_NAME%" >nul
if errorlevel 8 (
    echo robocopy failed.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$zip=Join-Path (Get-Location).Path '%ZIP_NAME%';" ^
  "if(Test-Path $zip){Remove-Item -LiteralPath $zip -Force};" ^
  "Compress-Archive -Path '%STAGE_DIR%\*' -DestinationPath $zip -Force;" ^
  "Write-Host 'Package created:' $zip"

if errorlevel 1 (
    echo.
    echo Package failed.
    pause
    exit /b 1
)

rmdir /s /q "%STAGE_DIR%"

echo.
echo Package created successfully.
echo Copy coldchain_transfer_package.zip to the new computer, unzip it, then run:
echo   1. first_setup.bat
echo   2. start_demo.bat
echo.
pause
