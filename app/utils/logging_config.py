# app/utils/logging_config.py
import logging
import os
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from typing import Optional

def setup_logging(
    log_file: Optional[str] = None,
    root_level: Optional[str] = None,
    console_level: Optional[str] = None,
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
    use_timed_rotation: bool = False,
    when: str = "midnight",
    interval: int = 1,
    force: bool = False,
) -> logging.Logger:
    """
    Configure project-wide logging. Call once on application startup.

    Parameters
    ----------
    log_file:
        Path to the log file. If None, uses LOG_FILE env or "logs/app.log".
    root_level:
        Root logger level string (e.g. "DEBUG", "INFO"). If None, reads LOG_LEVEL env or defaults to "INFO".
    console_level:
        Console handler level string. If None, reads LOG_CONSOLE_LEVEL env or defaults to "WARNING".
    max_bytes:
        Size in bytes for RotatingFileHandler.
    backup_count:
        Number of rotated files to keep.
    use_timed_rotation:
        If True, use TimedRotatingFileHandler instead of size-based rotation.
    when:
        Rotation interval for TimedRotatingFileHandler (e.g. "midnight").
    interval:
        Interval multiplier for timed rotation.
    force:
        If True, remove existing handlers and reconfigure. If False and handlers exist, function returns early.
    """

    # Resolve levels and file path from args or environment
    root_level = (root_level or os.getenv("LOG_LEVEL") or "INFO").upper()
    console_level = (console_level or os.getenv("LOG_CONSOLE_LEVEL") or "WARNING").upper()
    log_file = log_file or os.getenv("LOG_FILE", "logs/app.log")

    numeric_root_level = getattr(logging, root_level, logging.INFO)
    numeric_console_level = getattr(logging, console_level, logging.WARNING)

    root_logger = logging.getLogger()
    # If already configured and not forcing, update handler levels where appropriate and return
    if root_logger.handlers and not force:
        for h in root_logger.handlers:
            if isinstance(h, logging.StreamHandler):
                h.setLevel(numeric_console_level)
            else:
                h.setLevel(numeric_root_level)
        return root_logger

    # If forcing, remove existing handlers first
    if force and root_logger.handlers:
        for h in list(root_logger.handlers):
            root_logger.removeHandler(h)
            try:
                h.close()
            except Exception:
                pass

    # Set root level
    root_logger.setLevel(numeric_root_level)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(numeric_console_level)
    console_fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s - %(message)s", "%Y-%m-%d %H:%M:%S")
    console_handler.setFormatter(console_fmt)
    root_logger.addHandler(console_handler)

    # Ensure log directory exists
    log_dir = os.path.dirname(os.path.abspath(log_file))
    if log_dir and not os.path.exists(log_dir):
        try:
            os.makedirs(log_dir, exist_ok=True)
        except Exception:
            # If we can't create the directory, continue — console logging will still work
            pass

    # File handler (size-based or timed rotation)
    try:
        if use_timed_rotation:
            file_handler = TimedRotatingFileHandler(
                log_file, when=when, interval=interval, backupCount=backup_count, utc=True
            )
        else:
            file_handler = RotatingFileHandler(
                log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
            )
        file_handler.setLevel(numeric_root_level)
        file_fmt = logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s [%(process)d:%(threadName)s] - %(message)s", "%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(file_fmt)
        root_logger.addHandler(file_handler)
    except Exception:
        # If file handler creation fails for any reason (e.g., permissions), keep going with console only
        root_logger.exception("Failed to configure file logging handler (continuing with console only)")

    # Reduce verbosity for noisy third-party libraries
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("googleapiclient").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)

    return root_logger
