@echo off
chcp 65001 >nul
setlocal
title Building Family Time Launcher

set "PY=venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist FamilyTimeLauncher.spec del /q FamilyTimeLauncher.spec

echo Building executable with PyInstaller...
"%PY%" -m PyInstaller ^
  --onedir ^
  --noupx ^
  --noconsole ^
  --clean ^
  --name="FamilyTimeLauncher" ^
  --icon="assets\icon.ico" ^
  --add-data "assets;assets" ^
  --version-file="version.txt" ^
  family_time_launcher.py

if errorlevel 1 (
    echo [ERROR] Build failed. Temporary files kept for debugging.
    pause
    exit /b 1
)

if exist build rmdir /s /q build
if exist FamilyTimeLauncher.spec del /q FamilyTimeLauncher.spec
echo [SUCCESS] Built in dist\FamilyTimeLauncher
pause