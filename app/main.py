# app/main.py
import os
from fastapi import FastAPI
from dotenv import load_dotenv

# Load env first so logging config can read env vars
load_dotenv()

# Configure logging before importing other app modules
from app.utils.logging_config import setup_logging

setup_logging(
    log_file=os.getenv("LOG_FILE", "logs/app.log"),
    root_level=os.getenv("LOG_LEVEL", "INFO"),
    console_level=os.getenv("LOG_CONSOLE_LEVEL", "INFO"),
    max_bytes=int(os.getenv("LOG_MAX_BYTES", 10 * 1024 * 1024)),
    backup_count=int(os.getenv("LOG_BACKUP_COUNT", 5)),
    use_timed_rotation=(os.getenv("LOG_USE_TIMED_ROTATION", "false").lower() == "true"),
)

# Now normal imports (routers, DB) — do this after logging is configured
from app.api import batch  # import routers after logging is configured
from app.db.session import Base, engine
import logging

logger = logging.getLogger("app.main")

app = FastAPI(title="Batch Module API")

# include routers
app.include_router(batch.router)


@app.on_event("startup")
def startup():
    """
    App startup: ensure the DB tables exist (optional in production if you use migrations).
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables ensured (Base.metadata.create_all).")
    except Exception as e:
        logger.exception("Failed to create DB tables on startup: %s", e)

    logger.info("Application startup complete")
