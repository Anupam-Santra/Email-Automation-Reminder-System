# =============================================================================
# template_engine.py - Email Template Engine
# Email Automation & Reminder System
# =============================================================================

import os
import logging
from src.config import TEMPLATES_DIR, TEMPLATE_MAP

logger = logging.getLogger(__name__)


def load_template(reminder_type: str) -> str:
    """Load the email template for a given reminder type."""
    filename = TEMPLATE_MAP.get(reminder_type)
    if not filename:
        logger.warning(f"No template mapped for reminder type: '{reminder_type}'")
        return _default_template()

    filepath = os.path.join(TEMPLATES_DIR, filename)
    if not os.path.exists(filepath):
        logger.error(f"Template file not found: {filepath}")
        return _default_template()

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    logger.info(f"Loaded template: {filename}")
    return content


def personalize_template(template: str, contact: dict, reminder: dict) -> tuple[str, str]:
    """
    Fill in the template placeholders with actual contact and reminder data.
    Returns (subject, body) tuple.
    """
    placeholders = {
        "name"           : contact.get("name", "Valued Team Member"),
        "email"          : contact.get("email", ""),
        "department"     : contact.get("department", ""),
        "role"           : contact.get("role", ""),
        "subject"        : reminder.get("subject", "Reminder"),
        "scheduled_date" : reminder.get("scheduled_date", ""),
        "scheduled_time" : reminder.get("scheduled_time", ""),
        "priority"       : reminder.get("priority", ""),
        "notes"          : reminder.get("notes", ""),
        "reminder_type"  : reminder.get("reminder_type", ""),
    }

    try:
        filled = template.format(**placeholders)
    except KeyError as e:
        logger.error(f"Missing placeholder in template: {e}")
        filled = template  # return as-is on error

    # Split subject line from body
    lines = filled.strip().split("\n")
    subject = ""
    body_lines = []
    for i, line in enumerate(lines):
        if line.startswith("Subject:"):
            subject = line.replace("Subject:", "").strip()
        else:
            body_lines.append(line)

    body = "\n".join(body_lines).strip()
    return subject, body


def list_templates() -> list[dict]:
    """Return a list of all available templates with their content."""
    result = []
    for reminder_type, filename in TEMPLATE_MAP.items():
        filepath = os.path.join(TEMPLATES_DIR, filename)
        content = ""
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        result.append({
            "reminder_type" : reminder_type,
            "filename"      : filename,
            "content"       : content,
        })
    return result


def save_template(filename: str, content: str) -> bool:
    """Save/update a template file."""
    try:
        filepath = os.path.join(TEMPLATES_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"Template saved: {filename}")
        return True
    except Exception as e:
        logger.error(f"Error saving template {filename}: {e}")
        return False


def _default_template() -> str:
    """Fallback template when no specific template is found."""
    return (
        "Subject: {subject}\n\n"
        "Dear {name},\n\n"
        "This is a reminder: {subject}\n\n"
        "Scheduled: {scheduled_date} at {scheduled_time}\n"
        "Priority: {priority}\n"
        "Notes: {notes}\n\n"
        "Best Regards,\nAutomated Reminder System"
    )
