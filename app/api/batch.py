# app/api/batch.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from app.db.session import get_db, SessionLocal
from sqlalchemy.orm import Session
from app.services.batch_service import process_all_open_issues
import logging
import traceback

router = APIRouter(prefix="/api/batch", tags=["batch"])
logger = logging.getLogger("app.api.batch")


@router.post("/process_issues")
def process_issues(db: Session = Depends(get_db)):
    """
    Synchronous processing endpoint.
    This will run process_all_open_issues(db) and return after it finishes.
    """
    logger.info("Received request to process all open issues (sync)")
    try:
        process_all_open_issues(db)
        logger.info("Processing of open issues completed successfully (sync)")
        return {"status": "ok", "message": "Processing completed"}
    except Exception as e:
        logger.exception("Error while processing open issues (sync): %s", e)
        # Hide internal details from client
        raise HTTPException(status_code=500, detail="Failed to process open issues")


def _process_in_background_task():
    """
    Background task wrapper — creates its own DB session, runs processing,
    and ensures the session is closed and exceptions are logged.
    """
    db = SessionLocal()
    try:
        logger.info("Background task: starting processing of open issues")
        process_all_open_issues(db)
        logger.info("Background task: processing completed successfully")
    except Exception as e:
        # Log full traceback to file/console so you can debug later
        logger.exception("Background task: processing failed: %s\n%s", e, traceback.format_exc())
    finally:
        try:
            db.close()
        except Exception:
            logger.exception("Background task: failed to close DB session")


@router.post("/process_issues_async")
def process_issues_async(background_tasks: BackgroundTasks):
    """
    Non-blocking endpoint: schedules processing as a FastAPI BackgroundTask and returns immediately.
    The work will run in the same server process in the background.
    """
    logger.info("Received request to process all open issues (async); scheduling background task")
    try:
        background_tasks.add_task(_process_in_background_task)
        return {"status": "ok", "message": "Processing started in background"}
    except Exception as e:
        logger.exception("Failed to schedule background task: %s", e)
        raise HTTPException(status_code=500, detail="Failed to schedule background processing")
