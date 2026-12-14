@echo off
title 321 Code
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3.10+ was not found. Install Python and try again.
  pause
  exit /b 1
)
python -m pip show textual >nul 2>nul
if errorlevel 1 (
  echo Installing 321 Code terminal UI requirements...
  python -m pip install -r requirements.txt
)
python main.py
if errorlevel 1 pause
