@echo off
REM Network Deployment Script for Spiral Stair Visualizer
REM Copies built executable and supporting files to network location

setlocal enabledelayedexpansion

REM Set window title
title Deploying Spiral Stair Visualizer to Network

echo.
echo ========================================
echo   Network Deployment Script
echo ========================================
echo.

REM Configuration
set "BUILD_DIR=dist"
set "NETWORK_DIR=\\network\share\spiral_stair_visualizer"
set "APP_NAME=SpiralStairVisualizer"

REM Check if executable exists
if not exist "%BUILD_DIR%\%APP_NAME%.exe" (
    echo ERROR: Executable not found in %BUILD_DIR%
    echo Please run build_visualizer.bat first
    pause
    exit /b 1
)

REM Check if network location exists
echo Checking network location...
if not exist "%NETWORK_DIR%" (
    echo Creating network directory...
    mkdir "%NETWORK_DIR%" 2>nul
    if errorlevel 1 (
        echo ERROR: Cannot create network directory: %NETWORK_DIR%
        echo Please check network permissions and path
        pause
        exit /b 1
    )
)

REM Backup existing version if it exists
if exist "%NETWORK_DIR%\%APP_NAME%.exe" (
    echo Backing up existing version...
    for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set "datetime=%%I"
    set "timestamp=%datetime:~0,8%_%datetime:~8,6%"
    move "%NETWORK_DIR%\%APP_NAME%.exe" "%NETWORK_DIR%\%APP_NAME%_backup_%timestamp%.exe" >nul
    echo Previous version backed up.
)

REM Copy executable to network
echo.
echo Copying executable to network...
copy "%BUILD_DIR%\%APP_NAME%.exe" "%NETWORK_DIR%\" >nul
if errorlevel 1 (
    echo ERROR: Failed to copy executable to network
    pause
    exit /b 1
)

REM Copy launchers to network
echo Copying launcher scripts...
copy "launch_preview.bat" "%NETWORK_DIR%\" >nul
copy "launch_production.bat" "%NETWORK_DIR%\" >nul
copy "launch_dual_mode.bat" "%NETWORK_DIR%\" >nul

REM Copy configuration files
echo Copying configuration files...
if not exist "%NETWORK_DIR%\config" mkdir "%NETWORK_DIR%\config"
xcopy /E /Y /I "config\*.json" "%NETWORK_DIR%\config\" >nul

REM Copy documentation
echo Copying documentation...
if not exist "%NETWORK_DIR%\docs" mkdir "%NETWORK_DIR%\docs"
copy "Project_Genesis.md" "%NETWORK_DIR%\docs\" >nul
copy "docs\*.md" "%NETWORK_DIR%\docs\" >nul 2>nul

REM Create user guide
echo Creating user guide...
(
echo Spiral Stair Visualizer - User Guide
echo ====================================
echo.
echo LAUNCHING THE APPLICATION:
echo ---------------------------
echo 1. Double-click "launch_dual_mode.bat" for mode selection
echo 2. Double-click "launch_preview.bat" for 3D preview mode
echo 3. Double-click "launch_production.bat" for AutoCAD mode
echo.
echo PREVIEW MODE:
echo -------------
echo - Provides 3D visualization without AutoCAD
echo - Perfect for estimators, project managers, sales team
echo - Interactive rotation, zoom, and pan
echo - Screenshot and 3D model export
echo.
echo PRODUCTION MODE:
echo ----------------
echo - Generates actual AutoCAD drawings
echo - Requires AutoCAD 2025 running
echo - For fabrication and production
echo.
echo REQUIREMENTS:
echo --------------
echo Windows 10/11
echo 4GB RAM minimum ^(8GB recommended^)
echo Graphics card with OpenGL 3.2+
echo NO AutoCAD license required for Preview Mode
echo.
echo TROUBLESHOOTING:
echo ----------------
echo If the application doesn't start:
echo 1. Check that graphics drivers are up to date
echo 2. Temporarily disable antivirus
echo 3. Run as administrator
echo 4. Contact IT support
echo.
echo For technical support, contact: [Your support contact]
echo.
echo Documentation is available in the docs folder.
) > "%NETWORK_DIR%\README.txt"

REM Create version info file
echo Creating version info...
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set "datetime=%%I"
set "build_date=%datetime:~4,2%/%datetime:~6,2%/%datetime:~0,4%"
(
echo Version: 1.0
echo Build Date: %build_date%
echo Build System: %COMPUTERNAME%
echo Platform: Windows
echo.
echo This is the standalone version of Spiral Stair Visualizer.
echo No Python installation required.
) > "%NETWORK_DIR%\VERSION.txt"

REM Set network permissions
echo Setting network permissions...
echo Y | cacls "%NETWORK_DIR%" /T /G "Everyone:R" >nul 2>&1

echo.
echo ========================================
echo   DEPLOYMENT SUCCESSFUL!
echo ========================================
echo.
echo Application deployed to: %NETWORK_DIR%
echo Users can now run the application from the network location
echo.
echo Deployment summary:
echo - Executable: %APP_NAME%.exe
echo - Launchers: 3 batch files
echo - Configuration files: Included
echo - Documentation: Included
echo - User guide: README.txt
echo.
echo Network deployment is ready for use!
echo.

REM Ask if user wants to test the deployment
set /p test_deploy="Would you like to test the network deployment? (y/n): "
if /i "%test_deploy%"=="y" (
    echo Testing network deployment...
    start "" "%NETWORK_DIR%\%APP_NAME%.exe" --help
    timeout /t 3 >nul
    taskkill /f /im %APP_NAME%.exe >nul 2>&1
    echo Network deployment test completed.
)

echo.
echo Deployment process completed successfully!
pause
