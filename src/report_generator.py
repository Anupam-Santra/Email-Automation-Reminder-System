# =============================================================================
# report_generator.py - Report & Log Generation Module
# Email Automation & Reminder System
# =============================================================================

import os
import csv
import logging
import pandas as pd
from datetime import datetime
from src.config import REPORT_FILE, OUTPUTS_DIR

logger = logging.getLogger(__name__)

REPORT_HEADERS = [
    "reminder_id", "contact_id", "name", "email",
    "subject", "reminder_type", "status", "message", "timestamp",
]


def _ensure_report_exists():
    """Ensure the outputs directory and report file exist with headers."""
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    if not os.path.exists(REPORT_FILE):
        with open(REPORT_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REPORT_HEADERS)
            writer.writeheader()
        logger.info(f"Created report file: {REPORT_FILE}")


def append_to_report(result: dict):
    """Append a single email result record to the report CSV."""
    _ensure_report_exists()
    try:
        with open(REPORT_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REPORT_HEADERS, extrasaction="ignore")
            writer.writerow(result)
        logger.info(f"Report updated: {result.get('reminder_id')} → {result.get('status')}")
    except Exception as e:
        logger.error(f"Error appending to report: {e}")


def load_report() -> pd.DataFrame:
    """Load the current report CSV into a DataFrame."""
    _ensure_report_exists()
    try:
        df = pd.read_csv(REPORT_FILE)
        return df
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=REPORT_HEADERS)
    except Exception as e:
        logger.error(f"Error loading report: {e}")
        return pd.DataFrame(columns=REPORT_HEADERS)


def clear_report():
    """Clear all records from the report (keep headers)."""
    _ensure_report_exists()
    with open(REPORT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REPORT_HEADERS)
        writer.writeheader()
    logger.info("Report cleared.")


def get_report_summary() -> dict:
    """Return summary statistics from the current report."""
    df = load_report()
    if df.empty:
        return {
            "total": 0, "sent": 0, "failed": 0,
            "dry_run": 0, "success_rate": 0.0,
        }
    total    = len(df)
    sent     = len(df[df["status"] == "Sent"])
    failed   = len(df[df["status"] == "Failed"])
    dry_run  = len(df[df["status"] == "Dry-Run"])
    processed = sent + failed + dry_run
    rate     = round((sent + dry_run) / processed * 100, 1) if processed > 0 else 0.0
    return {
        "total"        : total,
        "sent"         : sent,
        "failed"       : failed,
        "dry_run"      : dry_run,
        "success_rate" : rate,
    }


def export_report_as_csv() -> str:
    """Return the CSV file path for download."""
    _ensure_report_exists()
    return REPORT_FILE
