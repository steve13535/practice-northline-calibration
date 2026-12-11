import calendar
from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from northline.models import Certificate, Reading, Staff
from northline.schemas import CertificateBody, ReadingView
from northline.services.workshop import event, in_state


def next_service_date(performed: date, months: int) -> date:
    absolute_month = performed.year * 12 + performed.month - 1 + months
    year, zero_month = divmod(absolute_month, 12)
    month = zero_month + 1
    return date(year, month, min(performed.day, calendar.monthrange(year, month)[1]))


def release(db: Session, job_id: int, actor: Staff, at: datetime) -> Certificate:
    job = in_state(db, job_id, "awaiting_review")
    instrument = job.instrument
    performed = job.completed_at.astimezone(UTC).date()
    due = (
        next_service_date(performed, instrument.interval_months) if job.outcome == "pass" else None
    )
    readings = db.scalars(
        select(Reading).where(Reading.job_id == job.id).order_by(Reading.position)
    ).all()
    technician = db.get(Staff, job.assigned_to_id)
    body = CertificateBody(
        customer=instrument.customer.name,
        asset_tag=instrument.asset_tag,
        serial_number=instrument.serial_number,
        description=instrument.description,
        unit=job.unit,
        tolerance=job.tolerance,
        outcome=job.outcome,
        performed_on=performed,
        next_due_on=due,
        technician=technician.display_name,
        released_by=actor.display_name,
        paper_reference=job.paper_reference,
        readings=[ReadingView.model_validate(r) for r in readings],
    )
    certificate = Certificate(
        job_id=job.id,
        number=f"NC-{at.year}-{job.id:06d}",
        released_at=at,
        released_by_id=actor.id,
        document=body.model_dump(mode="json"),
    )
    db.add(certificate)
    instrument.next_due_on = due
    job.state = "closed"
    event(db, job, actor, at, certificate.number)
    return certificate
