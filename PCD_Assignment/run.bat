@echo off
REM Quick start script for PyPDA (Windows)

echo ==========================================
echo PyPDA - Quick Start
echo ==========================================
echo.

REM Check if we're in the right directory
if not exist "app.py" (
    echo Error: app.py not found.
    echo Please run this script from the pypda\ directory
    exit /b 1
)

REM Check if Flask is installed
python -c "import flask" 2>nul
if errorlevel 1 (
    echo Flask not found. Installing...
    pip install -r requirements.txt
    echo.
)

echo Starting PyPDA server...
echo.
echo Once started, open your browser to:
echo   http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ==========================================
echo.

python app.py
