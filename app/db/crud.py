# app/db/crud.py
from sqlalchemy.orm import Session
from . import models

def get_all_active_issues(db: Session):
    return db.query(models.BatchIssue).filter(models.BatchIssue.is_deleted == False).all()

def get_batch_by_id(db: Session, batch_id: int):
    return db.query(models.Batch).filter(
        models.Batch.id == batch_id,
        models.Batch.is_deleted == False
    ).first()

def get_batch_qc_managers(db: Session, batch_id: int):
    """
    Returns only QC Manager user objects attached to this batch.
    Filters by user.role to avoid including the chef in the QC list.
    """
    managers = (
        db.query(models.User)
        .join(models.BatchQualityManager, models.BatchQualityManager.fk_user_id == models.User.id)
        .filter(models.BatchQualityManager.fk_batch_id == batch_id)
        .filter(models.User.role == "QC Manager")  # Only QC Managers
        .all()
    )
    return managers
