@echo off
echo 🎯 Installing Dependencies for New_UI Project
echo ==================================================
echo.
cd /d "%~dp0..\.."

echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python not found. Please install Python first.
    pause
    exit /b 1
)

echo.
echo Installing requirements from requirements.txt...
python -m pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo ❌ Installation failed. Trying individual packages...
    echo.
    echo Installing PySide6...
    python -m pip install PySide6>=6.5.0
    echo.
    echo Installing pywin32...
    python -m pip install pywin32>=227
    echo.
    echo Installing jsonschema...
    python -m pip install jsonschema>=4.0.0
)

echo.
echo ✅ Verifying installations...
echo.
echo Checking PySide6...
python -c "import PySide6; print('✓ PySide6 version:', PySide6.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ PySide6 installation failed
) else (
    echo ✓ PySide6 successfully installed
)

echo.
echo Checking pywin32...
python -c "import win32com.client; print('✓ pywin32 installed')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ pywin32 installation failed
) else (
    echo ✓ pywin32 successfully installed
)

echo.
echo Checking jsonschema...
python -c "import jsonschema; print('✓ jsonschema version:', jsonschema.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ jsonschema installation failed
) else (
    echo ✓ jsonschema successfully installed
)

echo.
echo ==================================================
echo Installation complete! You can now run the UI.
echo ==================================================
pause