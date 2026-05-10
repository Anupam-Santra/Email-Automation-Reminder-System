# =============================================================================
# scheduler.py - Reminder Scheduler Module
# Email Automation & Reminder System
# =============================================================================

import time
import logging
import threading
from datetime import datetime
from src.reminder_manager import get_due_reminders, update_reminder_status, load_reminders
from src.contact_manager import get_contact_by_id
from src.template_engine import load_template, personalize_template
from src.email_sender import send_email
from src.report_generator import append_to_report
from src.config import SCHEDULER_INTERVAL_SECONDS

logger = logging.getLogger(__name__)

# ── Scheduler State ───────────────────────────────────────────────────────────
_scheduler_thread: threading.Thread = None
_running: bool = False


def process_due_reminders(dry_run: bool = None) -> list[dict]:
    """
    Check for all due reminders, personalize and send them.
    Returns a list of result dicts for all processed reminders.
    """
    results = []
    due = get_due_reminders()

    if due.empty:
        logger.info("Scheduler: No due reminders found at this check.")
        return results

    logger.info(f"Scheduler: Found {len(due)} due reminder(s). Processing...")

    for _, reminder in due.iterrows():
        reminder_dict = reminder.to_dict()
        contact_id = int(reminder_dict.get("contact_id", 0))
        contact = get_contact_by_id(contact_id)

        if not contact:
            logger.warning(f"Contact ID {contact_id} not found — skipping reminder {reminder_dict['reminder_id']}")
            update_reminder_status(reminder_dict["reminder_id"], "Failed")
            result = {
                "reminder_id"   : reminder_dict["reminder_id"],
                "contact_id"    : contact_id,
                "name"          : "Unknown",
                "email"         : "Unknown",
                "subject"       : reminder_dict.get("subject", ""),
                "reminder_type" : reminder_dict.get("reminder_type", ""),
                "status"        : "Failed",
                "message"       : f"Contact ID {contact_id} not found",
                "timestamp"     : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            results.append(result)
            append_to_report(result)
            continue

        # Load and personalize the template
        template = load_template(reminder_dict["reminder_type"])
        subject, body = personalize_template(template, contact, reminder_dict)

        # Send or simulate the email
        send_result = send_email(
            to_email=contact["email"],
            to_name=contact["name"],
            subject=subject,
            body=body,
            dry_run=dry_run,
        )

        # Update reminder status
        update_reminder_status(reminder_dict["reminder_id"], send_result["status"])

        result = {
            "reminder_id"   : reminder_dict["reminder_id"],
            "contact_id"    : contact_id,
            "name"          : contact["name"],
            "email"         : contact["email"],
            "subject"       : subject,
            "reminder_type" : reminder_dict["reminder_type"],
            "status"        : send_result["status"],
            "message"       : send_result["message"],
            "timestamp"     : send_result["timestamp"],
        }
        results.append(result)
        append_to_report(result)

    return results


def run_all_pending(dry_run: bool = True) -> list[dict]:
    """
    Manually trigger sending for ALL pending reminders regardless of schedule.
    Used by the dashboard 'Run Now' button.
    """
    from src.reminder_manager import get_pending_reminders
    results = []
    pending = get_pending_reminders()

    if pending.empty:
        logger.info("No pending reminders to process.")
        return results

    logger.info(f"Manual run: Processing {len(pending)} pending reminder(s)...")

    for _, reminder in pending.iterrows():
        reminder_dict = reminder.to_dict()
        contact_id = int(reminder_dict.get("contact_id", 0))
        contact = get_contact_by_id(contact_id)

        if not contact:
            update_reminder_status(reminder_dict["reminder_id"], "Failed")
            result = {
                "reminder_id"   : reminder_dict["reminder_id"],
                "contact_id"    : contact_id,
                "name"          : "Unknown",
                "email"         : "Unknown",
                "subject"       : reminder_dict.get("subject", ""),
                "reminder_type" : reminder_dict.get("reminder_type", ""),
                "status"        : "Failed",
                "message"       : f"Contact ID {contact_id} not found",
                "timestamp"     : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            results.append(result)
            append_to_report(result)
            continue

        template = load_template(reminder_dict["reminder_type"])
        subject, body = personalize_template(template, contact, reminder_dict)

        send_result = send_email(
            to_email=contact["email"],
            to_name=contact["name"],
            subject=subject,
            body=body,
            dry_run=dry_run,
        )

        update_reminder_status(reminder_dict["reminder_id"], send_result["status"])

        result = {
            "reminder_id"   : reminder_dict["reminder_id"],
            "contact_id"    : contact_id,
            "name"          : contact["name"],
            "email"         : contact["email"],
            "subject"       : subject,
            "reminder_type" : reminder_dict["reminder_type"],
            "status"        : send_result["status"],
            "message"       : send_result["message"],
            "timestamp"     : send_result["timestamp"],
        }
        results.append(result)
        append_to_report(result)

    return results


def _scheduler_loop(dry_run: bool):
    """Internal loop that runs periodically to check for due reminders."""
    global _running
    logger.info("Scheduler thread started.")
    while _running:
        logger.info("Scheduler: Checking for due reminders...")
        try:
            process_due_reminders(dry_run=dry_run)
        except Exception as e:
            logger.error(f"Scheduler error: {e}")
        time.sleep(SCHEDULER_INTERVAL_SECONDS)
    logger.info("Scheduler thread stopped.")


def start_scheduler(dry_run: bool = True):
    """Start the background scheduler thread."""
    global _scheduler_thread, _running
    if _running:
        logger.warning("Scheduler is already running.")
        return
    _running = True
    _scheduler_thread = threading.Thread(
        target=_scheduler_loop,
        args=(dry_run,),
        daemon=True,
        name="ReminderScheduler",
    )
    _scheduler_thread.start()
    logger.info("Background scheduler started.")


def stop_scheduler():
    """Stop the background scheduler thread."""
    global _running
    _running = False
    logger.info("Scheduler stop requested.")


def is_scheduler_running() -> bool:
    return _running
