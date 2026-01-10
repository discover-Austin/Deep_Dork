@echo off
REM Security Intelligence Platform - Windows Installer
REM This script installs all dependencies and sets up the application

echo ========================================
echo Security Intelligence Platform Installer
echo ========================================
echo.

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.9+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [1/3] Python found
python --version

echo.
echo [2/3] Installing dependencies...
echo This may take 2-5 minutes...
echo.

REM Try to install all requirements
pip install -r requirements.txt --user

if errorlevel 1 (
    echo.
    echo WARNING: Some packages failed to install
    echo Trying minimal installation...
    echo.
    pip install --user customtkinter aiohttp dnspython aiosqlite pyyaml beautifulsoup4 requests networkx
)

echo.
echo [3/3] Creating directories...
if not exist "data" mkdir data
if not exist "logs" mkdir logs

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo To run the application:
echo   python main.py
echo.
echo Or double-click: run.bat
echo.
pause
