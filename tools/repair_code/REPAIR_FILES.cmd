@echo off
title BIM Tasks - repair program files
cd /d "%~dp0"
if not exist "%~dp0repair.ps1" (
  echo ERROR: extract the whole zip first ^(right click - Extract All^), then run this file from the extracted folder.
  pause
  exit /b 1
)
net session >nul 2>&1
if errorlevel 1 (
  echo Please right click this file - Run as administrator.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0repair.ps1" -Repair
echo.
echo Finished. Press any key to close.
pause >nul
