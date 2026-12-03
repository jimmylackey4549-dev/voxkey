@echo off
title VoxKey
cd /d "%~dp0"

echo ============================================
echo   Starting VoxKey...
echo ============================================
echo.

REM --- Check for Python -------------------------------------------------
python --version >nul 2>&1
if errorlevel 1 (
  echo Python isn't installed yet.
  echo.
  echo VoxKey needs Python 3.10 or newer to run.
  echo   1. Get it from  https://www.python.org/downloads/  ^(or the Microsoft Store^)
  echo   2. On the installer, CHECK "Add Python to PATH"
  echo   3. Then double-click this file again.
  echo.
  pause
  exit /b
)

REM --- Create the private environment on first run ----------------------
if not exist ".venv\" (
  echo Setting up VoxKey for the first time...
  python -m venv .venv
)

call ".venv\Scripts\activate.bat"

REM --- Always make sure dependencies are installed (safe to repeat) -----
echo Checking / installing VoxKey's components ^(first time takes a few minutes^)...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Something went wrong installing components. Check your internet and run this again.
  pause
  exit /b
)

echo.
echo ============================================
echo   VoxKey is starting. Hold RIGHT ALT and speak.
echo   Close this window to stop VoxKey.
echo ============================================
echo.
python voxkey.py

pause
