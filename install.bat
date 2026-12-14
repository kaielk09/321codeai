@echo off
title 321 Code - Installer
cd /d "%~dp0"
echo.
echo  321 CODE - INSTALLER
echo  Installing the private runtime and dependencies...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if errorlevel 1 (
  echo.
  echo Installation failed. See the error above.
  pause
  exit /b 1
)
echo.
echo Starting 321 Code...
call "%LOCALAPPDATA%\321Code\bin\321.cmd"
