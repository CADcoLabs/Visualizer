@echo off
REM Spiral Stair Visualizer - Preview Mode Launcher
REM Launches 3D visualization mode using CadQuery + PyVista

setlocal enabledelayedexpansion

REM Set window title
title Spiral Stair Visualizer - Preview Mode

REM Display startup banner
echo.
echo ========================================
echo   Spiral Stair Visualizer - Preview Mode
echo ========================================
echo.
echo Starting 3D visualization system...
echo This provides interactive 3D viewing without AutoCAD.
echo.

REM Set environment variables
set SPIRAL_STAIR_MODE=preview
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

REM Launch the application
echo Launching Preview Mode...
python scripts\launch_dual_mode.py preview

REM Check exit code
if errorlevel 1 (
    echo.
    echo ERROR: Failed to launch Preview Mode
    echo Please check that all dependencies are installed:
    echo   - CadQuery
    echo   - PyVista
    echo   - pyvistaqt  
    echo   - PySide6
    echo.
    echo To install dependencies, run:
    echo   pip install cadquery pyvista pyvistaqt PySide6
    echo.
    pause
    exit /b 1
)

echo.
echo Preview Mode closed.
pause
