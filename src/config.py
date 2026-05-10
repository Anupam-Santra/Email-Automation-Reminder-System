# =============================================================================
# config.py - Central Configuration File
# Email Automation & Reminder System
# =============================================================================

import os
from dotenv import load_dotenv

load_dotenv()

# ── Email SMTP Settings ───────────────────────────────────────────────────────
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "your_email@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "your_app_password")
SENDER_NAME = os.getenv("SENDER_NAME", "Automation System")

# ── Dry Run Mode ──────────────────────────────────────────────────────────────
# When True, no real emails are sent. Everything is simulated and logged.
DRY_RUN = os.getenv("DRY_RUN", "True").lower() == "true"

# ── File Paths ────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR        = os.path.join(BASE_DIR, "data")
TEMPLATES_DIR   = os.path.join(BASE_DIR, "templates")
OUTPUTS_DIR     = os.path.join(BASE_DIR, "outputs")
LOGS_DIR        = os.path.join(BASE_DIR, "logs")

CONTACTS_FILE   = os.path.join(DATA_DIR, "contacts.csv")
REMINDERS_FILE  = os.path.join(DATA_DIR, "reminders.csv")
REPORT_FILE     = os.path.join(OUTPUTS_DIR, "email_report.csv")
LOG_FILE        = os.path.join(LOGS_DIR, "automation.log")

# ── Template Mapping ──────────────────────────────────────────────────────────
TEMPLATE_MAP = {
    "Meeting Alert"      : "meeting_alert.txt",
    "HR Reminder"        : "hr_reminder.txt",
    "Follow-up"          : "follow_up.txt",
    "Payment Reminder"   : "payment_reminder.txt",
    "Task Notification"  : "task_notification.txt",
    "Webinar Reminder"   : "webinar_reminder.txt",
}

# ── Scheduler Settings ────────────────────────────────────────────────────────
SCHEDULER_INTERVAL_SECONDS = 60   # how often the scheduler checks for due reminders

# ── Dashboard Settings ────────────────────────────────────────────────────────
DASHBOARD_HOST = "127.0.0.1"
DASHBOARD_PORT = 8050
DASHBOARD_DEBUG = False
