@echo off
chcp 65001 >nul 2>&1
title NEXUS — Installer
cd /d "%~dp0"

echo ========================================
echo  NEXUS Agent — Installation
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found. Install Python 3.11+
    pause
    exit /b 1
)

echo [1/3] Installing llama-cpp-python...
pip install llama-cpp-python

echo [2/3] Installing PyQt6...
pip install PyQt6

echo [3/3] Installing pystray + Pillow...
pip install pystray Pillow psutil

echo.
echo ========================================
echo  Done! Run: start.bat
echo ========================================
pause
