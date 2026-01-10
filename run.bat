@echo off
REM Security Intelligence Platform - Launcher

echo Starting Security Intelligence Platform...
echo.

REM Check if we're in the right directory
if not exist "main.py" (
    echo ERROR: main.py not found!
    echo Please run this script from the Deep_Dork directory
    pause
    exit /b 1
)

REM Create directories if they don't exist
if not exist "data" mkdir data
if not exist "logs" mkdir logs

REM Run the application
python main.py

REM If python fails, try python3
if errorlevel 1 (
    python3 main.py
)

REM If still fails, show error
if errorlevel 1 (
    echo.
    echo ERROR: Failed to start application
    echo.
    echo Please make sure:
    echo 1. Python 3.9+ is installed
    echo 2. Dependencies are installed (run install.bat)
    echo 3. You're in the correct directory
    echo.
    pause
)
