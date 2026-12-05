from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

from app.services import dispatch

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=schemas.JobOut, status_code=201)
def create_job(payload: schemas.JobCreate, db: Session = Depends(get_db)):
    if db.get(models.Customer, payload.customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    job = models.Job(**payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("", response_model=list[schemas.JobOut])
def list_jobs(
    status: models.JobStatus | None = None,
    customer_id: int | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(models.Job).order_by(models.Job.id.desc())
    if status is not None:
        stmt = stmt.where(models.Job.status == status)
    if customer_id is not None:
        stmt = stmt.where(models.Job.customer_id == customer_id)
    return db.scalars(stmt.offset(skip).limit(limit)).all()


@router.get("/{job_id}", response_model=schemas.JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(models.Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/assign", response_model=schemas.JobOut)
def assign_job(
    job_id: int, payload: schemas.AssignRequest, db: Session = Depends(get_db)
):
    return dispatch.assign_job(db, job_id, payload.driver_id, payload.vehicle_id)


@router.post("/{job_id}/status", response_model=schemas.JobOut)
def update_job_status(
    job_id: int, payload: schemas.StatusUpdate, db: Session = Depends(get_db)
):
    return dispatch.change_status(db, job_id, payload.status)


@router.post("/{job_id}/unassign", response_model=schemas.JobOut)
def unassign_job(job_id: int, db: Session = Depends(get_db)):
    return dispatch.unassign_job(db, job_id)