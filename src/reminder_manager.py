# =============================================================================
# reminder_manager.py - Reminder Management Module
# Email Automation & Reminder System
# =============================================================================

import pandas as pd
import os
import logging
from datetime import datetime
from src.config import REMINDERS_FILE

logger = logging.getLogger(__name__)

REMINDER_TYPES = [
    "Meeting Alert",
    "HR Reminder",
    "Follow-up",
    "Payment Reminder",
    "Task Notification",
    "Webinar Reminder",
]

PRIORITY_LEVELS = ["High", "Medium", "Low"]
STATUS_OPTIONS  = ["Pending", "Sent", "Failed", "Cancelled"]


def load_reminders() -> pd.DataFrame:
    """Load all reminders from the reminders CSV file."""
    try:
        if not os.path.exists(REMINDERS_FILE):
            logger.error(f"Reminders file not found: {REMINDERS_FILE}")
            return pd.DataFrame()
        df = pd.read_csv(REMINDERS_FILE)
        logger.info(f"Loaded {len(df)} reminders.")
        return df
    except Exception as e:
        logger.error(f"Error loading reminders: {e}")
        return pd.DataFrame()


def add_reminder(
    contact_id: int,
    reminder_type: str,
    subject: str,
    scheduled_date: str,
    scheduled_time: str,
    priority: str,
    notes: str,
) -> bool:
    """Add a new reminder entry to the CSV."""
    try:
        df = load_reminders()
        # Generate next reminder ID
        if df.empty:
            new_id = "R001"
        else:
            last_num = int(df["reminder_id"].str.replace("R", "").astype(int).max())
            new_id = f"R{str(last_num + 1).zfill(3)}"

        new_row = {
            "reminder_id"    : new_id,
            "contact_id"     : contact_id,
            "reminder_type"  : reminder_type,
            "subject"        : subject,
            "scheduled_date" : scheduled_date,
            "scheduled_time" : scheduled_time,
            "priority"       : priority,
            "status"         : "Pending",
            "notes"          : notes,
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(REMINDERS_FILE, index=False)
        logger.info(f"Added reminder {new_id} for contact {contact_id}")
        return True
    except Exception as e:
        logger.error(f"Error adding reminder: {e}")
        return False


def delete_reminder(reminder_id: str) -> bool:
    """Delete a reminder by reminder_id."""
    try:
        df = load_reminders()
        if df[df["reminder_id"] == reminder_id].empty:
            return False
        df = df[df["reminder_id"] != reminder_id]
        df.to_csv(REMINDERS_FILE, index=False)
        logger.info(f"Deleted reminder {reminder_id}")
        return True
    except Exception as e:
        logger.error(f"Error deleting reminder: {e}")
        return False


def update_reminder_status(reminder_id: str, status: str) -> bool:
    """Update the status of a specific reminder."""
    try:
        df = load_reminders()
        idx = df.index[df["reminder_id"] == reminder_id]
        if idx.empty:
            return False
        df.at[idx[0], "status"] = status
        df.to_csv(REMINDERS_FILE, index=False)
        logger.info(f"Updated reminder {reminder_id} → status: {status}")
        return True
    except Exception as e:
        logger.error(f"Error updating reminder status: {e}")
        return False


def get_pending_reminders() -> pd.DataFrame:
    """Get all reminders with status = Pending."""
    df = load_reminders()
    if df.empty:
        return df
    return df[df["status"] == "Pending"]


def get_due_reminders() -> pd.DataFrame:
    """Get reminders that are due now (scheduled_date == today, scheduled_time <= now)."""
    df = get_pending_reminders()
    if df.empty:
        return df
    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    current_time_str = now.strftime("%H:%M")
    due = df[
        (df["scheduled_date"] == today_str) &
        (df["scheduled_time"] <= current_time_str)
    ]
    return due


def get_reminders_summary() -> dict:
    """Return summary counts for dashboard metrics."""
    df = load_reminders()
    if df.empty:
        return {"total": 0, "pending": 0, "sent": 0, "failed": 0, "cancelled": 0}
    return {
        "total"     : len(df),
        "pending"   : len(df[df["status"] == "Pending"]),
        "sent"      : len(df[df["status"] == "Sent"]),
        "failed"    : len(df[df["status"] == "Failed"]),
        "cancelled" : len(df[df["status"] == "Cancelled"]),
    }
