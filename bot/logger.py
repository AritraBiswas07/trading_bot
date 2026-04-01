import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(log_file="bot.log"):
    """
    Sets up a logger that outputs to a rotating file.
    The console output is handled separately by Typer/Rich for UX, so this is strictly
    for audit/debugging purposes.
    """
    logger = logging.getLogger("binance_bot")
    logger.setLevel(logging.DEBUG)

    # Avoid adding handlers multiple times if instantiated repeatedly
    if not logger.handlers:
        # 5 MB max size, 3 backups max
        handler = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=3)
        handler.setLevel(logging.DEBUG)

        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger

log = setup_logger()
