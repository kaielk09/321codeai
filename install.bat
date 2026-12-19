@echo off
title 321 Code - Installer
cd /d "%~dp0"
echo.
echo  321 CODE - INSTALATOR
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if errorlevel 1 (
  echo.
  echo Instalacja nie powiodla sie. Sprawdz komunikat bledu powyzej.
  pause
  exit /b 1
)
echo.
echo Gotowe! Wpisz w nowym oknie CMD: 321 code
echo Odinstalowanie: 321 uninstall
pause
