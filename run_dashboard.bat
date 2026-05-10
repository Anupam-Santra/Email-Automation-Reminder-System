@echo off
REM ─────────────────────────────────────────────────────────────
REM run_dashboard.bat — Launch the Enterprise Dashboard (Windows)
REM Email Automation & Reminder System
REM ─────────────────────────────────────────────────────────────

echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║    EMAIL AUTOMATION ^& REMINDER SYSTEM           ║
echo  ║    Launching Enterprise Dashboard...            ║
echo  ╚══════════════════════════════════════════════════╝
echo.

REM Activate virtual environment if it exists
IF EXIST "venv\Scripts\activate.bat" (
    echo  [INFO] Activating virtual environment...
    call venv\Scripts\activate.bat
)

echo  [INFO] Starting Dashboard at http://127.0.0.1:8050
echo  [INFO] Press Ctrl+C to stop the server
echo.

python dashboard.py

pause
