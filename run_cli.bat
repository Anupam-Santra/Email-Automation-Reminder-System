@echo off
REM ─────────────────────────────────────────────────────────────
REM run_cli.bat — Run Email Automation in CLI mode (Windows)
REM Email Automation & Reminder System
REM ─────────────────────────────────────────────────────────────

echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║    EMAIL AUTOMATION ^& REMINDER SYSTEM           ║
echo  ║    CLI Dry-Run Mode                             ║
echo  ╚══════════════════════════════════════════════════╝
echo.

IF EXIST "venv\Scripts\activate.bat" (
    echo  [INFO] Activating virtual environment...
    call venv\Scripts\activate.bat
)

echo  [INFO] Running all pending reminders (Dry-Run)...
echo.

python main.py

pause
