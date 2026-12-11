from sqlalchemy import select, text
from sqlalchemy.orm import Session

from northline.models import Customer, Instrument, Staff


def load_demo(db: Session) -> bool:
    db.execute(text("SELECT pg_advisory_xact_lock(7341901)"))
    if db.scalar(select(Customer.id).where(Customer.code == "MERE")):
        return False
    db.add_all(
        [
            Staff(login="desk", display_name="Ruth Ellis", role="desk"),
            Staff(login="bench", display_name="Imani Cole", role="technician"),
            Staff(login="release", display_name="Sam West", role="supervisor"),
        ]
    )
    customer = Customer(code="MERE", name="Merewater Engineering")
    db.add(customer)
    db.flush()
    db.add(
        Instrument(
            customer_id=customer.id,
            asset_tag="PG-14",
            serial_number="GP-7741",
            description="Line pressure gauge",
            unit="bar",
            tolerance="0.0500",
            interval_months=12,
        )
    )
    return True
