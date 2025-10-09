@echo off
REM Spiral Stair Visualizer Build Script
REM Creates standalone executable using PyInstaller

setlocal enabledelayedexpansion

REM Set window title
title Building Spiral Stair Visualizer

echo.
echo ========================================
echo   Building Spiral Stair Visualizer
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10 or later
    pause
    exit /b 1
)

REM Check if PyInstaller is available
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller
        pause
        exit /b 1
    )
)

REM Check if required dependencies are available
echo Checking dependencies...
python -c "import cadquery, pyvista, PySide6" >nul 2>&1
if errorlevel 1 (
    echo WARNING: Some dependencies may be missing
    echo Installing missing dependencies...
    pip install cadquery pyvista pyvistaqt PySide6
)

REM Create build directory
if not exist "build" mkdir build
if not exist "dist" mkdir dist

REM Build the executable
echo.
echo Building executable...
echo This may take several minutes...
echo.

pyinstaller build\visualizer.spec --clean --noconfirm

REM Check if build was successful
if exist "dist\SpiralStairVisualizer.exe" (
    echo.
    echo ========================================
    echo   BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Executable created: dist\SpiralStairVisualizer.exe
    echo Size: 
    dir "dist\SpiralStairVisualizer.exe" | find "SpiralStairVisualizer.exe"
    echo.
    echo You can now distribute the standalone executable
    echo It does not require Python or any dependencies to be installed
    echo.
    
    REM Test the executable
    echo Testing executable (quick startup test)...
    timeout /t 2 >nul
    start "" /MIN "dist\SpiralStairVisualizer.exe" --help
    timeout /t 3 >nul
    taskkill /f /im SpiralStairVisualizer.exe >nul 2>&1
    echo Executable test completed.
    
) else (
    echo.
    echo ========================================
    echo   BUILD FAILED!
    echo ========================================
    echo.
    echo Please check the error messages above
    echo Common issues:
    echo   - Missing dependencies
    echo   - Antivirus blocking the build
    echo   - Insufficient disk space
    echo.
    pause
    exit /b 1
)

echo.
echo Build process completed.
pause
