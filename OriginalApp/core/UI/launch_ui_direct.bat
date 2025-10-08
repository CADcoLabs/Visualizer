@echo off
REM New_UI PySide6 Launcher - Git Bash Required for AutoCAD COM
REM Based on proven Original_UnAltered pattern with 82.6% success rate

echo 🎯 Starting New_UI Spiral Stair Creator...
echo ==================================================
echo.

REM Try to find Git Bash installation
set GITBASH_PATH=""
if exist "C:\Program Files\Git\bin\bash.exe" (
    set GITBASH_PATH="C:\Program Files\Git\bin\bash.exe"
) else if exist "C:\Program Files (x86)\Git\bin\bash.exe" (
    set GITBASH_PATH="C:\Program Files (x86)\Git\bin\bash.exe"
) else (
    echo ERROR: Git Bash not found. Please install Git for Windows.
    echo Git Bash is required for proper AutoCAD COM interface access.
    echo Download from: https://git-scm.com/download/win
    echo.
    echo For development/testing, you can use Mock Mode in any shell:
    echo   set AUTOCAD_MOCK_MODE=true
    echo   python -m core.UI.main_ui
    echo.
    pause
    exit /b 1
)

echo Using Git Bash: %GITBASH_PATH%
echo.

REM Get the directory where this batch file is located and navigate to project root
set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%..\..\
set UNIX_PROJECT_ROOT=%PROJECT_ROOT:\=/%
set UNIX_PROJECT_ROOT=%UNIX_PROJECT_ROOT:C:=/c%

REM Set default value if AUTOCAD_MOCK_MODE is not set
if "%AUTOCAD_MOCK_MODE%"=="" set AUTOCAD_MOCK_MODE=false

echo Environment: AUTOCAD_MOCK_MODE=%AUTOCAD_MOCK_MODE%
echo Project Root: %PROJECT_ROOT%
echo.

REM Launch PySide6 UI through Git Bash with proper environment and variable inheritance
%GITBASH_PATH% -c "export AUTOCAD_MOCK_MODE='%AUTOCAD_MOCK_MODE%' && cd '%UNIX_PROJECT_ROOT%' && python -m core.UI.main_ui"

echo.
echo UI session completed.
pause