# =============================================================================
# contact_manager.py - Contact Management Module
# Email Automation & Reminder System
# =============================================================================

import pandas as pd
import os
import logging
from src.config import CONTACTS_FILE

logger = logging.getLogger(__name__)


def load_contacts() -> pd.DataFrame:
    """Load all contacts from the contacts CSV file."""
    try:
        if not os.path.exists(CONTACTS_FILE):
            logger.error(f"Contacts file not found: {CONTACTS_FILE}")
            return pd.DataFrame()
        df = pd.read_csv(CONTACTS_FILE)
        logger.info(f"Loaded {len(df)} contacts from {CONTACTS_FILE}")
        return df
    except Exception as e:
        logger.error(f"Error loading contacts: {e}")
        return pd.DataFrame()


def get_contact_by_id(contact_id: int) -> dict:
    """Fetch a single contact by ID. Returns a dict or empty dict."""
    df = load_contacts()
    if df.empty:
        return {}
    result = df[df["id"] == contact_id]
    if result.empty:
        logger.warning(f"Contact ID {contact_id} not found.")
        return {}
    return result.iloc[0].to_dict()


def add_contact(name: str, email: str, department: str, role: str, phone: str) -> bool:
    """Add a new contact to the CSV file."""
    try:
        df = load_contacts()
        new_id = int(df["id"].max()) + 1 if not df.empty else 1
        new_row = {
            "id": new_id,
            "name": name,
            "email": email,
            "department": department,
            "role": role,
            "phone": phone,
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(CONTACTS_FILE, index=False)
        logger.info(f"Added new contact: {name} ({email})")
        return True
    except Exception as e:
        logger.error(f"Error adding contact: {e}")
        return False


def delete_contact(contact_id: int) -> bool:
    """Delete a contact by ID."""
    try:
        df = load_contacts()
        if df[df["id"] == contact_id].empty:
            logger.warning(f"Cannot delete — contact ID {contact_id} not found.")
            return False
        df = df[df["id"] != contact_id]
        df.to_csv(CONTACTS_FILE, index=False)
        logger.info(f"Deleted contact ID {contact_id}")
        return True
    except Exception as e:
        logger.error(f"Error deleting contact: {e}")
        return False


def update_contact(contact_id: int, **kwargs) -> bool:
    """Update fields of an existing contact."""
    try:
        df = load_contacts()
        idx = df.index[df["id"] == contact_id]
        if idx.empty:
            logger.warning(f"Cannot update — contact ID {contact_id} not found.")
            return False
        for key, value in kwargs.items():
            if key in df.columns:
                df.at[idx[0], key] = value
        df.to_csv(CONTACTS_FILE, index=False)
        logger.info(f"Updated contact ID {contact_id}: {kwargs}")
        return True
    except Exception as e:
        logger.error(f"Error updating contact: {e}")
        return False


def search_contacts(query: str) -> pd.DataFrame:
    """Search contacts by name, email, department, or role."""
    df = load_contacts()
    if df.empty:
        return df
    query = query.lower()
    mask = (
        df["name"].str.lower().str.contains(query, na=False) |
        df["email"].str.lower().str.contains(query, na=False) |
        df["department"].str.lower().str.contains(query, na=False) |
        df["role"].str.lower().str.contains(query, na=False)
    )
    return df[mask]
