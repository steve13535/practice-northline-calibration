from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from northline.errors import Conflict, Missing, is_constraint
from northline.models import Instrument, Job, JobEvent, Reading, Staff
from northline.schemas import Booking, DigitalCompletion, PaperCompletion


def event(db: Session, job: Job, actor: Staff, at: datetime, note: str | None = None) -> None:
    db.add(JobEvent(job_id=job.id, actor_id=actor.id, state=job.state, occurred_at=at, note=note))


def receive(db: Session, data: Booking, actor: Staff, at: datetime) -> Job:
    instrument = db.get(Instrument, data.instrument_id)
    if instrument is None:
        raise Missing("Instrument")
    job = Job(
        **data.model_dump(),
        state="received",
        received_at=at,
        received_by_id=actor.id,
        unit=instrument.unit,
        tolerance=instrument.tolerance,
    )
    db.add(job)
    try:
        db.flush()
    except IntegrityError as exc:
        if is_constraint(exc, "ix_jobs_instrument_open"):
            raise Conflict("This instrument already has an open job.") from exc
        raise
    event(db, job, actor, at)
    return job


def in_state(db: Session, job_id: int, state: str) -> Job:
    job = db.scalar(select(Job).where(Job.id == job_id).with_for_update())
    if job is None:
        raise Missing("Job")
    if job.state != state:
        raise Conflict(f"Action requires {state}. This job is {job.state}.")
    return job


def start(db: Session, job_id: int, actor: Staff, at: datetime) -> Job:
    job = in_state(db, job_id, "received")
    job.assigned_to_id = actor.id
    job.state = "on_bench"
    event(db, job, actor, at)
    return job


def complete(
    db: Session, job_id: int, data: PaperCompletion | DigitalCompletion, actor: Staff, at: datetime
) -> Job:
    job = in_state(db, job_id, "on_bench")
    if job.assigned_to_id != actor.id:
        raise HTTPException(403, "Only the assigned technician can submit this job.")
    job.state = "awaiting_review"
    if isinstance(data, PaperCompletion):
        job.outcome = data.outcome
        job.paper_reference = data.paper_reference
    else:
        job.outcome = "pass"
        for position, point in enumerate(data.readings, start=1):
            db.add(Reading(job_id=job.id, position=position, **point.model_dump()))
            if abs(point.observed - point.nominal) > job.tolerance:
                job.outcome = "fail"
    job.completed_at = at
    event(db, job, actor, at, data.note)
    return job


def cancel(db: Session, job_id: int, reason: str, actor: Staff, at: datetime) -> Job:
    job = in_state(db, job_id, "received")
    job.state = "cancelled"
    event(db, job, actor, at, reason)
    return job
