from fastapi import APIRouter, Query
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from northline.access import DB, Actor, Desk
from northline.errors import Conflict, Missing, is_constraint
from northline.models import Customer, Instrument
from northline.schemas import CustomerView, InstrumentCreate, InstrumentView

router = APIRouter(tags=["Catalogue"])


@router.get("/customers", response_model=list[CustomerView])
def customers(db: DB, actor: Actor):
    return db.scalars(select(Customer).order_by(Customer.name, Customer.id)).all()


@router.get("/instruments", response_model=list[InstrumentView])
def instruments(
    db: DB,
    actor: Actor,
    customer_id: int | None = None,
    q: str | None = Query(None, max_length=60),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    stmt = select(Instrument)
    if customer_id is not None:
        stmt = stmt.where(Instrument.customer_id == customer_id)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(Instrument.asset_tag.ilike(pattern), Instrument.serial_number.ilike(pattern))
        )
    return db.scalars(
        stmt.order_by(Instrument.asset_tag, Instrument.id).limit(limit).offset(offset)
    ).all()


@router.get("/instruments/{instrument_id}", response_model=InstrumentView)
def instrument(instrument_id: int, db: DB, actor: Actor):
    row = db.get(Instrument, instrument_id)
    if row is None:
        raise Missing("Instrument")
    return row


@router.post("/instruments", response_model=InstrumentView, status_code=201)
def register(data: InstrumentCreate, db: DB, actor: Desk):
    if db.get(Customer, data.customer_id) is None:
        raise Missing("Customer")
    row = Instrument(**data.model_dump())
    row.asset_tag = row.asset_tag.upper()
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        if is_constraint(exc, "uq_instrument_customer_tag"):
            raise Conflict("This customer already has an instrument with that asset tag.") from exc
        raise
    return row
