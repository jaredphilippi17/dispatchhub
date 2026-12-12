from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.deps import require_driver
from app.services import dispatch

router = APIRouter(prefix="/me/jobs", tags=["driver"])

DRIVER_ALLOWED = {models.JobStatus.EN_ROUTE, models.JobStatus.DELIVERED}


@router.get("", response_model=list[schemas.JobOut])
def list_my_jobs(
    user: models.User = Depends(require_driver), db: Session = Depends(get_db)
):
    stmt = (
        select(models.Job)
        .where(models.Job.driver_id == user.driver_id)
        .order_by(models.Job.id.desc())
    )
    return db.scalars(stmt).all()


@router.post("/{job_id}/status", response_model=schemas.JobOut)
def update_my_job_status(
    job_id: int,
    payload: schemas.StatusUpdate,
    user: models.User = Depends(require_driver),
    db: Session = Depends(get_db),
):
    job = db.get(models.Job, job_id)
    # 404 (not 403) for other drivers' jobs, so job IDs can't be probed
    if job is None or job.driver_id != user.driver_id:
        raise HTTPException(status_code=404, detail="Job not found")
    if payload.status not in DRIVER_ALLOWED:
        raise HTTPException(
            status_code=403, detail="Drivers can only mark jobs en_route or delivered"
        )
    return dispatch.change_status(db, job_id, payload.status)