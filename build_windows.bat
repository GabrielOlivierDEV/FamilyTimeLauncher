@echo off
chcp 65001 >nul
title Building Family Time Launcher

echo ==========================================
echo Cleaning previous builds...
echo ==========================================
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist FamilyTimeLauncher.spec del /q FamilyTimeLauncher.spec

REM If you use a virtual environment (venv), uncomment the line below:
REM call venv\Scripts\activate.bat

echo.
echo ==========================================
echo Building executable with PyInstaller...
echo ==========================================
python -m PyInstaller ^
  --onedir ^
  --noupx ^
  --noconsole ^
  --name="FamilyTimeLauncher" ^
  --icon=assets\icon.ico ^
  --add-data "assets;assets" ^
  --version-file=version.txt ^
  family_time_launcher.py

echo.
if %errorlevel% equ 0 (
    echo Cleaning up temporary build files...
    if exist build rmdir /s /q build
    if exist FamilyTimeLauncher.spec del /q FamilyTimeLauncher.spec
    echo [SUCCESS] Executable built in dist\FamilyTimeLauncher!
) else (
    echo [ERROR] Build failed. Temporary files kept for debugging.
)

echo.
pause
