@echo off
REM Spiral Stair - Production Mode Launcher  
REM Launches AutoCAD production mode for drawing generation

setlocal enabledelayedexpansion

REM Set window title
title Spiral Stair - Production Mode

REM Display startup banner
echo.
echo ========================================
echo     Spiral Stair - Production Mode
echo ========================================
echo.
echo Starting AutoCAD production system...
echo This generates actual AutoCAD drawings for fabrication.
echo.

REM Set environment variables
set SPIRAL_STAIR_MODE=production
set PYTHONPATH=%~dp0;%PYTHONPATH%

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10 or later
    pause
    exit /b 1
)

REM Change to script directory
cd /d "%~dp0"

REM Check if OriginalApp exists
if not exist "OriginalApp" (
    echo ERROR: OriginalApp not found
    echo Production mode requires the OriginalApp directory
    echo Please ensure New_UI is properly installed
    echo.
    pause
    exit /b 1
)

REM Check if AutoCAD is running
echo Checking for AutoCAD...
python -c "import win32com.client; autocad = win32com.client.Dispatch('AutoCAD.Application'); print('AutoCAD found')" >nul 2>&1
if errorlevel 1 (
    echo WARNING: AutoCAD may not be running
    echo Please ensure AutoCAD 2025 is running with an active drawing
    echo.
    echo Continue anyway? (y/n)
    set /p choice=
    if /i "!choice!" neq "y" (
        echo Launch cancelled.
        pause
        exit /b 1
    )
)

REM Launch the application
echo Launching Production Mode...
python scripts\launch_dual_mode.py production

REM Check exit code
if errorlevel 1 (
    echo.
    echo ERROR: Failed to launch Production Mode
    echo Please check that:
    echo   - AutoCAD 2025 is running
    echo   - An active drawing is open
    echo   - All dependencies are installed
    echo.
    pause
    exit /b 1
)

echo.
echo Production Mode closed.
pause
