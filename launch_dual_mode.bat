@echo off
REM Spiral Stair - Dual Mode Launcher
REM Launches with mode selection dialog

setlocal enabledelayedexpansion

REM Set window title
title Spiral Stair - Dual Mode Launcher

REM Display startup banner
echo.
echo ========================================
echo    Spiral Stair - Dual Mode Launcher
echo ========================================
echo.
echo Checking available modes...
echo.

REM Set environment variables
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

REM Check available modes
echo Checking dependencies...
python scripts\launch_dual_mode.py --list-modes

echo.
echo Choose an option:
echo 1) Launch with Mode Selection Dialog
echo 2) Force Preview Mode
echo 3) Force Production Mode  
echo 4) List Available Modes
echo 5) Exit
echo.

set /p choice=Enter your choice (1-5): 

if "%choice%"=="1" (
    echo.
    echo Launching Dual Mode with selection dialog...
    python scripts\launch_dual_mode.py dual
) else if "%choice%"=="2" (
    echo.
    echo Launching Preview Mode...
    python scripts\launch_dual_mode.py preview
) else if "%choice%"=="3" (
    echo.
    echo Launching Production Mode...
    python scripts\launch_dual_mode.py production
) else if "%choice%"=="4" (
    echo.
    python scripts\launch_dual_mode.py --list-modes
    echo.
    pause
    goto :start
) else if "%choice%"=="5" (
    echo.
    echo Goodbye!
    pause
    exit /b 0
) else (
    echo Invalid choice. Please try again.
    echo.
    pause
    goto :start
)

REM Check exit code
if errorlevel 1 (
    echo.
    echo ERROR: Failed to launch application
    echo Please check the error messages above
    echo.
    pause
    exit /b 1
)

echo.
echo Application closed.
pause

:start
cls
goto :eof
