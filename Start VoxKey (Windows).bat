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
  echo   1. Get it from  https://www.python.org/downloads/
  echo   2. On the installer, CHECK "Add Python to PATH"
  echo   3. Then double-click this file again.
  echo.
  pause
  exit /b
)

REM --- Create a private virtual env on first run ------------------------
if not exist ".venv\" (
  echo First run: setting up VoxKey. This takes a few minutes...
  python -m venv .venv
  call ".venv\Scripts\activate.bat"
  python -m pip install --upgrade pip
  pip install -r requirements.txt
) else (
  call ".venv\Scripts\activate.bat"
)

echo.
echo Hold your push-to-talk key (right Alt by default) and speak.
echo Close this window to stop VoxKey.
echo.
python voxkey.py

pause
