import logging
from datetime import UTC, datetime

from fastapi import APIRouter
from sqlalchemy import select

from northline.access import DB, Actor, Supervisor
from northline.errors import Missing
from northline.models import Certificate, Job, Reading
from northline.schemas import CertificateView, ReadingView
from northline.services.certificates import release

router = APIRouter(tags=["Quality"])
log = logging.getLogger(__name__)


@router.get("/jobs/{job_id}/readings", response_model=list[ReadingView])
def readings(job_id: int, db: DB, actor: Actor):
    if db.get(Job, job_id) is None:
        raise Missing("Job")
    return db.scalars(
        select(Reading).where(Reading.job_id == job_id).order_by(Reading.position)
    ).all()


@router.post("/jobs/{job_id}/release", response_model=CertificateView, status_code=201)
def release_certificate(job_id: int, db: DB, actor: Supervisor):
    cert = release(db, job_id, actor, datetime.now(UTC))
    db.commit()
    log.info("Certificate %s released for job %s by staff %s", cert.number, job_id, actor.id)
    return cert


@router.get("/jobs/{job_id}/certificate", response_model=CertificateView)
def job_certificate(job_id: int, db: DB, actor: Actor):
    cert = db.get(Certificate, job_id)
    if cert is None:
        raise Missing("Issued certificate")
    return cert


@router.get("/certificates/{number}", response_model=CertificateView)
def find_certificate(number: str, db: DB, actor: Actor):
    cert = db.scalar(select(Certificate).where(Certificate.number == number))
    if cert is None:
        raise Missing("Issued certificate")
    return cert
