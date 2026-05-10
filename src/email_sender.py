# =============================================================================
# email_sender.py - Email Sending Module (Real + Dry Run)
# Email Automation & Reminder System
# =============================================================================

import smtplib
import logging
from email.message import EmailMessage
from datetime import datetime
from src.config import (
    SMTP_HOST, SMTP_PORT, EMAIL_ADDRESS, EMAIL_PASSWORD,
    SENDER_NAME, DRY_RUN
)

logger = logging.getLogger(__name__)


def send_email(
    to_email: str,
    to_name: str,
    subject: str,
    body: str,
    dry_run: bool = None,
) -> dict:
    """
    Send an email. If dry_run is True (or DRY_RUN env is True),
    simulate sending and log instead of actually sending.

    Returns a result dict with keys:
        status   : "Sent" | "Failed" | "Dry-Run"
        message  : Human-readable result
        timestamp: ISO timestamp
    """
    if dry_run is None:
        dry_run = DRY_RUN

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ── DRY RUN MODE ──────────────────────────────────────────────────────────
    if dry_run:
        log_msg = (
            f"[DRY-RUN] Email simulated → To: {to_name} <{to_email}> | "
            f"Subject: {subject}"
        )
        logger.info(log_msg)
        print(f"\n{'='*65}")
        print(f"  📧  DRY-RUN EMAIL PREVIEW")
        print(f"{'='*65}")
        print(f"  To      : {to_name} <{to_email}>")
        print(f"  Subject : {subject}")
        print(f"  Time    : {timestamp}")
        print(f"{'─'*65}")
        print(body)
        print(f"{'='*65}\n")
        return {
            "status"    : "Dry-Run",
            "message"   : f"Simulated email to {to_email}",
            "timestamp" : timestamp,
        }

    # ── REAL EMAIL MODE ───────────────────────────────────────────────────────
    try:
        msg = EmailMessage()
        msg["From"]    = f"{SENDER_NAME} <{EMAIL_ADDRESS}>"
        msg["To"]      = f"{to_name} <{to_email}>"
        msg["Subject"] = subject
        msg.set_content(body)

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        logger.info(f"[SENT] Email sent → {to_name} <{to_email}> | Subject: {subject}")
        return {
            "status"    : "Sent",
            "message"   : f"Email sent successfully to {to_email}",
            "timestamp" : timestamp,
        }

    except smtplib.SMTPAuthenticationError:
        err = "SMTP Authentication Failed. Check EMAIL_ADDRESS and EMAIL_PASSWORD."
        logger.error(f"[FAILED] {err} → {to_email}")
        return {"status": "Failed", "message": err, "timestamp": timestamp}

    except smtplib.SMTPException as e:
        err = f"SMTP Error: {str(e)}"
        logger.error(f"[FAILED] {err} → {to_email}")
        return {"status": "Failed", "message": err, "timestamp": timestamp}

    except Exception as e:
        err = f"Unexpected error: {str(e)}"
        logger.error(f"[FAILED] {err} → {to_email}")
        return {"status": "Failed", "message": err, "timestamp": timestamp}
