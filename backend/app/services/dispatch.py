from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.models import DriverStatus, JobStatus


class DispatchError(Exception):
    """A business-rule violation, with the HTTP status it should map to."""

    def __init__(self, message: str, status_code: int = 409):
        self.message = message
        self.status_code = status_code


# Which status changes are allowed via the status endpoint.
# PENDING -> ASSIGNED happens only through assign_job.
ALLOWED_TRANSITIONS = {
    JobStatus.PENDING: {JobStatus.CANCELLED},
    JobStatus.ASSIGNED: {JobStatus.EN_ROUTE, JobStatus.CANCELLED},
    JobStatus.EN_ROUTE: {JobStatus.DELIVERED, JobStatus.CANCELLED},
}

ACTIVE_STATUSES = [JobStatus.ASSIGNED, JobStatus.EN_ROUTE]


def _get_job(db: Session, job_id: int) -> models.Job:
    # with_for_update locks the row until commit, so two requests
    # can't modify the same job at the same time.
    job = db.get(models.Job, job_id, with_for_update=True)
    if job is None:
        raise DispatchError("Job not found", 404)
    return job


def _release_driver(db: Session, driver_id: int | None) -> None:
    if driver_id is None:
        return
    driver = db.get(models.Driver, driver_id, with_for_update=True)
    if driver is not None:
        driver.status = DriverStatus.AVAILABLE


def assign_job(
    db: Session, job_id: int, driver_id: int, vehicle_id: int | None = None
) -> models.Job:
    job = _get_job(db, job_id)
    if job.status != JobStatus.PENDING:
        raise DispatchError(
            f"Only pending jobs can be assigned (job is {job.status.value})"
        )

    driver = db.get(models.Driver, driver_id, with_for_update=True)
    if driver is None:
        raise DispatchError("Driver not found", 404)
    if driver.status != DriverStatus.AVAILABLE:
        raise DispatchError(f"Driver is not available (status: {driver.status.value})")

    if vehicle_id is not None:
        vehicle = db.get(models.Vehicle, vehicle_id)
        if vehicle is None:
            raise DispatchError("Vehicle not found", 404)
        if not vehicle.is_active:
            raise DispatchError("Vehicle is not active")
        in_use = db.scalar(
            select(models.Job.id)
            .where(
                models.Job.vehicle_id == vehicle_id,
                models.Job.status.in_(ACTIVE_STATUSES),
            )
            .limit(1)
        )
        if in_use is not None:
            raise DispatchError("Vehicle is already on another active job")
        job.vehicle_id = vehicle_id

    job.driver_id = driver_id
    job.status = JobStatus.ASSIGNED
    driver.status = DriverStatus.ON_JOB
    db.commit()
    db.refresh(job)
    return job


def change_status(db: Session, job_id: int, new_status: JobStatus) -> models.Job:
    job = _get_job(db, job_id)
    allowed = ALLOWED_TRANSITIONS.get(job.status, set())
    if new_status not in allowed:
        raise DispatchError(
            f"Cannot move job from {job.status.value} to {new_status.value}"
        )

    job.status = new_status
    if new_status in (JobStatus.DELIVERED, JobStatus.CANCELLED):
        _release_driver(db, job.driver_id)
    db.commit()
    db.refresh(job)
    return job


def unassign_job(db: Session, job_id: int) -> models.Job:
    job = _get_job(db, job_id)
    if job.status != JobStatus.ASSIGNED:
        raise DispatchError(
            f"Only assigned jobs can be unassigned (job is {job.status.value})"
        )

    _release_driver(db, job.driver_id)
    job.driver_id = None
    job.vehicle_id = None
    job.status = JobStatus.PENDING
    db.commit()
    db.refresh(job)
    return job