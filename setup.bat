@echo off
REM ─────────────────────────────────────────────────────────────
REM setup.bat — One-click project setup for Windows
REM Email Automation & Reminder System
REM ─────────────────────────────────────────────────────────────

echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║    EMAIL AUTOMATION ^& REMINDER SYSTEM           ║
echo  ║    Project Setup Script                         ║
echo  ╚══════════════════════════════════════════════════╝
echo.

echo  [STEP 1] Checking Python installation...
python --version
IF ERRORLEVEL 1 (
    echo  [ERROR] Python not found. Please install Python 3.9+ from python.org
    pause
    exit /b 1
)

echo.
echo  [STEP 2] Creating virtual environment...
python -m venv venv
echo  [OK] Virtual environment created.

echo.
echo  [STEP 3] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo  [STEP 4] Upgrading pip...
python -m pip install --upgrade pip --quiet

echo.
echo  [STEP 5] Installing project dependencies...
pip install -r requirements.txt

echo.
echo  [STEP 6] Creating .env from example (if not exists)...
IF NOT EXIST ".env" (
    copy .env.example .env
    echo  [OK] .env file created. Edit it with your credentials.
) ELSE (
    echo  [SKIP] .env already exists.
)

echo.
echo  [STEP 7] Creating output directories...
IF NOT EXIST "outputs" mkdir outputs
IF NOT EXIST "logs"    mkdir logs
IF NOT EXIST "images"  mkdir images
echo  [OK] Directories ready.

echo.
echo  ════════════════════════════════════════════════════
echo   SETUP COMPLETE!
echo.
echo   To run the Dashboard  : double-click run_dashboard.bat
echo   To run CLI mode       : double-click run_cli.bat
echo   Dashboard URL         : http://127.0.0.1:8050
echo  ════════════════════════════════════════════════════
echo.
pause
