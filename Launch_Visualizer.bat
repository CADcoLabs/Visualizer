@echo off
REM ============================================================================
REM VISUALIZER - Spiral Stair Configuration UI Launcher
REM ============================================================================
REM
REM This launcher starts the VISUALIZER application for spiral stair
REM configuration, input validation, and IBC compliance checking.
REM
REM NO AutoCAD required - NO 3D graphics output
REM Focus: Input validation and compliance checking only
REM
REM ============================================================================

setlocal enabledelayedexpansion

REM Set window title
title VISUALIZER - Spiral Stair Configuration UI

REM Display startup banner
echo.
echo ========================================================================
echo   VISUALIZER - Spiral Stair Configuration UI
echo ========================================================================
echo.
echo   Purpose: Input validation and IBC compliance checking
echo   Mode:    Configuration only (no graphics output)
echo.
echo ========================================================================
echo.

REM Change to script directory
cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.10 or later from:
    echo   https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Display Python version
echo [Checking Python version...]
python --version
echo.

REM Set environment for mock mode (no AutoCAD)
set AUTOCAD_MOCK_MODE=true

REM Launch the application
echo [Launching VISUALIZER UI...]
echo.
python scripts\simple_launch.py

REM Check exit code
if errorlevel 1 (
    echo.
    echo ========================================================================
    echo ERROR: Application failed to launch
    echo ========================================================================
    echo.
    echo Common issues:
    echo   1. Missing Python dependencies
    echo   2. PySide6 not installed
    echo.
    echo To install required dependencies:
    echo   pip install PySide6
    echo.
    pause
    exit /b 1
)

REM Normal exit - terminal will close automatically
echo.
echo [VISUALIZER closed normally - closing terminal...]
REM Removed 'pause' so terminal auto-closes when UI exits
REM If you want to see error messages, the terminal stays open on errors (see line 73)
pause
