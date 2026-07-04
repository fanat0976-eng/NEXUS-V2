@echo off
chcp 65001 >nul 2>&1
title NEXUS Agent
cd /d "%~dp0"

echo ========================================
echo  NEXUS Agent v0.1.0
echo ========================================
echo.

REM Kill previous NEXUS instances if hanging
echo [1/2] Checking for previous NEXUS...
tasklist /FI "WINDOWTITLE eq NEXUS*" /NH 2>nul | find /I "NEXUS" >nul
if not errorlevel 1 (
    echo [*] Killing previous NEXUS instance...
    taskkill /F /FI "WINDOWTITLE eq NEXUS*" >nul 2>&1
    timeout /t 1 >nul
)

REM Kill any orphaned python processes from NEXUS
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /NH 2^>nul ^| find /I "python"') do (
    wmic process where "ProcessId=%%a" get CommandLine 2>nul | find /I "nexus" >nul
    if not errorlevel 1 (
        echo [*] Killing orphaned NEXUS process %%a...
        taskkill /F /PID %%a >nul 2>&1
    )
)

echo [2/2] Starting NEXUS...
echo.
python -m nexus.main
pause
