# =============================================================================
# logger_setup.py - Logging Configuration
# Email Automation & Reminder System
# =============================================================================

import logging
import os
from src.config import LOG_FILE, LOGS_DIR


def setup_logging():
    """Configure application-wide logging to both file and console."""
    os.makedirs(LOGS_DIR, exist_ok=True)

    log_format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )

    # Suppress noisy third-party loggers
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    logger = logging.getLogger(__name__)
    logger.info("=" * 60)
    logger.info("  Email Automation & Reminder System — Starting Up")
    logger.info("=" * 60)
