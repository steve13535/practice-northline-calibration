from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from northline.demo_catalogue import ASSETS, CUSTOMERS
from northline.models import Customer, Instrument, Job, Staff
from northline.schemas import Booking, DigitalCompletion, Measurement, PaperCompletion
from northline.services import workshop
from northline.services.certificates import release

# Customer references on the local delivery notes are stable across refreshes.
# Account, asset tag, days since intake, point reached, worksheet and service level.
DELIVERIES = [
    ("ME-4801", "MERE", "PG-14", 390, "issued", "paper", "standard"),
    ("FC-1781", "FELL", "TH-02", 190, "issued", "digital", "standard"),
    ("AP-8270", "ASTR", "DT-21", 170, "issued", "digital", "standard"),
    ("OP-5528", "ORCH", "BL-04", 345, "issued", "paper", "standard"),
    ("ME-4960", "MERE", "DT-03", 60, "issued", "digital", "standard"),
    ("OP-5581", "ORCH", "TH-07", 32, "issued_fail", "digital", "standard"),
    ("FC-1830", "FELL", "PT-01", 20, "cancelled", "paper", "standard"),
    ("AP-8400", "ASTR", "PG-14", 12, "issued", "digital", "expedite"),
    ("ME-5012", "MERE", "TW-11", 5, "review", "paper", "standard"),
    ("OR-5700", "ORCH", "CL-12", 4, "review", "digital", "standard"),
    ("ME-5013", "MERE", "PG-14", 3, "on_bench", "digital", "standard"),
    ("FC-1862", "FELL", "TH-09", 2, "received", "digital", "expedite"),
    ("AP-8488", "ASTR", "TW-06", 1, "received", "digital", "standard"),
    ("FC-1865", "FELL", "TH-02", 1, "received", "digital", "standard"),
]


def load_demo(db: Session) -> bool:
    db.execute(text("SELECT pg_advisory_xact_lock(7341901)"))
    changed = False
    people = {p.login: p for p in db.scalars(select(Staff))}
    for login, name, role in [
        ("desk", "Ruth Ellis", "desk"),
        ("bench", "Imani Cole", "technician"),
        ("release", "Sam West", "supervisor"),
    ]:
        if login not in people:
            people[login] = Staff(login=login, display_name=name, role=role)
            db.add(people[login])
            changed = True
    customers = {c.code: c for c in db.scalars(select(Customer))}
    for code, name in CUSTOMERS.items():
        if code not in customers:
            customers[code] = Customer(code=code, name=name)
            db.add(customers[code])
            changed = True
    db.flush()
    items = {}
    for asset in ASSETS:
        customer_id = customers[asset.account].id
        item = db.scalar(
            select(Instrument).where(
                Instrument.customer_id == customer_id, Instrument.asset_tag == asset.tag
            )
        )
        if item is None:
            item = Instrument(
                customer_id=customer_id,
                asset_tag=asset.tag,
                serial_number=asset.serial,
                description=asset.description,
                unit=asset.unit,
                tolerance=asset.tolerance,
                interval_months=asset.months,
            )
            db.add(item)
            changed = True
        items[asset.account, asset.tag] = item
    db.flush()
    today = datetime.now(UTC).replace(hour=8, minute=30, second=0, microsecond=0)
    for ref, code, tag, age, stage, form, priority in DELIVERIES:
        item = items[code, tag]
        existing = db.scalar(
            select(Job.id).where(Job.instrument_id == item.id, Job.customer_ref == ref)
        )
        if existing:
            continue
        busy = db.scalar(
            select(Job.id).where(
                Job.instrument_id == item.id,
                Job.state.in_(["received", "on_bench", "awaiting_review"]),
            )
        )
        if busy:
            continue
        at = today - timedelta(days=age)
        data = Booking(
            instrument_id=item.id,
            customer_ref=ref,
            intake_note="Routine service from " + code,
            priority=priority,
            target_on=(at + timedelta(days=2 if priority == "expedite" else 7)).date(),
        )
        job = workshop.receive(db, data, people["desk"], at)
        changed = True
        if stage == "received":
            continue
        if stage == "cancelled":
            workshop.cancel(
                db, job.id, "Collected before test", people["desk"], at + timedelta(hours=1)
            )
            continue
        workshop.start(db, job.id, people["bench"], at + timedelta(hours=1))
        if stage == "on_bench":
            continue
        if form == "paper":
            result = PaperCompletion(outcome="pass", paper_reference=f"WS-{ref}")
        else:
            error = item.tolerance + Decimal("0.01") if stage == "issued_fail" else Decimal("0")
            result = DigitalCompletion(
                readings=[
                    Measurement(label="Low point", nominal=Decimal("0"), observed=Decimal("0")),
                    Measurement(
                        label="Working point", nominal=Decimal("10"), observed=Decimal("10") + error
                    ),
                ]
            )
        workshop.complete(db, job.id, result, people["bench"], at + timedelta(hours=3))
        if stage.startswith("issued"):
            release(db, job.id, people["release"], at + timedelta(hours=5))
    return changed
