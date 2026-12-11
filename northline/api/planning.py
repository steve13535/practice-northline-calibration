from datetime import UTC, date, datetime, timedelta

from fastapi import APIRouter, Query
from sqlalchemy import case, select

from northline.access import DB, Actor, Desk
from northline.errors import Missing
from northline.models import Customer, Instrument, Job
from northline.schemas import BenchItem, InstrumentView, RecallItem, ServicePlan

router = APIRouter(tags=["Planning"])


@router.put("/instruments/{instrument_id}/service-plan", response_model=InstrumentView)
def replace_plan(instrument_id: int, data: ServicePlan, db: DB, actor: Desk):
    item = db.scalar(select(Instrument).where(Instrument.id == instrument_id).with_for_update())
    if item is None:
        raise Missing("Instrument")
    item.interval_months = data.interval_months
    item.tolerance = data.tolerance
    db.commit()
    return item


@router.get("/queues/bench", response_model=list[BenchItem])
def bench_queue(
    db: DB, actor: Actor, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)
):
    today = datetime.now(UTC).date()
    priority_order = case((Job.priority == "expedite", 0), else_=1)
    jobs = db.scalars(
        select(Job)
        .where(Job.state.in_(["received", "on_bench"]))
        .order_by(priority_order, Job.target_on.nulls_last(), Job.received_at, Job.id)
        .limit(limit)
        .offset(offset)
    )
    return [
        BenchItem(
            job_id=job.id,
            customer=job.instrument.customer.name,
            asset_tag=job.instrument.asset_tag,
            state=job.state,
            priority=job.priority,
            target_on=job.target_on,
            late=job.target_on is not None and job.target_on < today,
        )
        for job in jobs
    ]


@router.get("/reports/recalls", response_model=list[RecallItem])
def recall_list(
    db: DB,
    actor: Actor,
    through: date | None = None,
    customer_id: int | None = None,
    limit: int = Query(100, ge=1, le=250),
    offset: int = Query(0, ge=0),
):
    cutoff = through or datetime.now(UTC).date() + timedelta(days=30)
    stmt = (
        select(
            Instrument.id.label("instrument_id"),
            Instrument.asset_tag,
            Customer.code.label("customer_code"),
            Customer.name.label("customer"),
            Instrument.serial_number,
            Instrument.next_due_on,
        )
        .join(Customer, Customer.id == Instrument.customer_id)
        .where(Instrument.next_due_on <= cutoff)
        .order_by(Instrument.next_due_on, Customer.name, Instrument.id)
    )
    if customer_id is not None:
        stmt = stmt.where(Instrument.customer_id == customer_id)
    return db.execute(stmt.limit(limit).offset(offset)).mappings().all()
