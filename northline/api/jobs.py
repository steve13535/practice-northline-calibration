from datetime import UTC, datetime

from fastapi import APIRouter, Query
from sqlalchemy import select

from northline.access import DB, Actor, Desk, Technician
from northline.errors import Missing
from northline.models import Job, JobEvent
from northline.schemas import (
    Booking,
    DigitalCompletion,
    EventView,
    JobView,
    PaperCompletion,
    Reason,
    State,
)
from northline.services import workshop

router = APIRouter(prefix="/jobs", tags=["Workshop"])


@router.get("", response_model=list[JobView])
def list_jobs(
    db: DB,
    actor: Actor,
    state: State | None = None,
    instrument_id: int | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    stmt = select(Job)
    if state:
        stmt = stmt.where(Job.state == state)
    if instrument_id is not None:
        stmt = stmt.where(Job.instrument_id == instrument_id)
    return db.scalars(
        stmt.order_by(Job.received_at.desc(), Job.id.desc()).offset(offset).limit(limit)
    ).all()


@router.get("/{job_id}", response_model=JobView)
def detail(job_id: int, db: DB, actor: Actor):
    job = db.get(Job, job_id)
    if job is None:
        raise Missing("Job")
    return job


@router.get("/{job_id}/events", response_model=list[EventView])
def history(job_id: int, db: DB, actor: Actor):
    if db.get(Job, job_id) is None:
        raise Missing("Job")
    return db.scalars(
        select(JobEvent)
        .where(JobEvent.job_id == job_id)
        .order_by(JobEvent.occurred_at, JobEvent.id)
    ).all()


@router.post("", response_model=JobView, status_code=201)
def book(data: Booking, db: DB, actor: Desk):
    job = workshop.receive(db, data, actor, datetime.now(UTC))
    db.commit()
    return job


@router.post("/{job_id}/start", response_model=JobView)
def start(job_id: int, db: DB, actor: Technician):
    job = workshop.start(db, job_id, actor, datetime.now(UTC))
    db.commit()
    return job


@router.post("/{job_id}/complete", response_model=JobView)
def finish(job_id: int, data: PaperCompletion | DigitalCompletion, db: DB, actor: Technician):
    job = workshop.complete(db, job_id, data, actor, datetime.now(UTC))
    db.commit()
    return job


@router.post("/{job_id}/cancel", response_model=JobView)
def cancel(job_id: int, data: Reason, db: DB, actor: Desk):
    job = workshop.cancel(db, job_id, data.reason, actor, datetime.now(UTC))
    db.commit()
    return job
