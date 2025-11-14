import logging
import os
from logging.handlers import RotatingFileHandler

# Single place to configure logging for the whole bot
# Usage from other files:
#   from utils.logger import get_logger
#   log = get_logger(__name__)
#   log.info("hello")

LOG_FILE_NAME = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "bot.log")

# Format example:
# 2025-11-08 10:30:01 | INFO  | market_orders | Placing MARKET BUY BTCUSDT qty=0.001
LOG_FORMAT = "%(asctime)s | %(levelname)-5s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Create the root-level logger only once
_configured = False

def _configure_root_logger():
    global _configured
    if _configured:
        return

    # Make sure the directory for bot.log exists (it does: project root)
    # Rotating log: keeps file size reasonable (e.g., 2 MB, up to 3 backups)
    file_handler = RotatingFileHandler(
        LOG_FILE_NAME, maxBytes=2_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

    # Console handler prints short messages to terminal
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

    root = logging.getLogger("bot")  # single app-wide logger name
    root.setLevel(logging.INFO)
    root.addHandler(file_handler)
    root.addHandler(console_handler)
    root.propagate = False  # don't double-log to default root

    _configured = True


def get_logger(name: str = "app") -> logging.Logger:
    """
    Returns a child logger that writes to bot.log and console
    with a consistent format. 'name' should usually be __name__ of the caller.
    """
    _configure_root_logger()
    return logging.getLogger("bot").getChild(_sanitize_name(name))


def _sanitize_name(name: str) -> str:
    # Keep logger names clean (no long paths)
    # e.g., "src.market_orders" or "market_orders"
    return str(name).replace("\\", "/").split("/")[-1]
