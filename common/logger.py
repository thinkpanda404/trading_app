import logging
import os


def init_logger(name: str) -> logging.Logger:
    """Set up a consistent logger across master and workers."""
    level = os.getenv("APP_LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    return logging.getLogger(name)

