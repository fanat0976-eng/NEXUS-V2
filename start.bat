@echo off
chcp 65001 >nul 2>&1
title NEXUS Agent
cd /d "%~dp0"

echo ========================================
echo  NEXUS Agent v0.1.0
echo ========================================
echo.

python -m nexus.main
pause
