from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Staff(Base):
    __tablename__ = "staff"
    __table_args__ = (
        CheckConstraint("role in ('desk', 'technician', 'supervisor')", name="staff_role"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(40), unique=True)
    display_name: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(20))
    token_digest: Mapped[str | None] = mapped_column(String(64), unique=True)


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True)
    name: Mapped[str] = mapped_column(String(120))


class Instrument(Base):
    __tablename__ = "instruments"
    __table_args__ = (
        UniqueConstraint("customer_id", "asset_tag", name="uq_instrument_customer_tag"),
        Index("ix_instruments_next_due", "next_due_on"),
        CheckConstraint("tolerance > 0", name="positive_tolerance"),
        CheckConstraint("interval_months between 1 and 60", name="valid_service_interval"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    asset_tag: Mapped[str] = mapped_column(String(40))
    serial_number: Mapped[str] = mapped_column(String(60))
    description: Mapped[str] = mapped_column(String(140))
    unit: Mapped[str] = mapped_column(String(16))
    tolerance: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    interval_months: Mapped[int]
    next_due_on: Mapped[date | None]
    customer: Mapped[Customer] = relationship()


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        CheckConstraint(
            "state in ('received','on_bench','awaiting_review','closed','cancelled')",
            name="job_state",
        ),
        CheckConstraint("outcome in ('pass','fail')", name="job_outcome"),
        CheckConstraint("priority in ('standard', 'expedite')", name="job_priority"),
        Index(
            "ix_jobs_instrument_open",
            "instrument_id",
            unique=True,
            postgresql_where=text("state IN ('received', 'on_bench', 'awaiting_review')"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"))
    state: Mapped[str] = mapped_column(String(24))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    received_by_id: Mapped[int] = mapped_column(ForeignKey("staff.id"))
    assigned_to_id: Mapped[int | None] = mapped_column(ForeignKey("staff.id"))
    priority: Mapped[str] = mapped_column(String(12), server_default="standard")
    target_on: Mapped[date | None]
    customer_ref: Mapped[str | None] = mapped_column(String(60))
    intake_note: Mapped[str] = mapped_column(String(500))
    unit: Mapped[str] = mapped_column(String(16))
    tolerance: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    outcome: Mapped[str | None] = mapped_column(String(8))
    paper_reference: Mapped[str | None] = mapped_column(String(60))
    instrument: Mapped[Instrument] = relationship()


class JobEvent(Base):
    __tablename__ = "job_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    state: Mapped[str] = mapped_column(String(24))
    actor_id: Mapped[int] = mapped_column(ForeignKey("staff.id"))
    note: Mapped[str | None] = mapped_column(String(500))


class Reading(Base):
    __tablename__ = "readings"
    __table_args__ = (UniqueConstraint("job_id", "position", name="uq_reading_position"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"))
    position: Mapped[int]
    label: Mapped[str] = mapped_column(String(60))
    nominal: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    observed: Mapped[Decimal] = mapped_column(Numeric(12, 4))


class Certificate(Base):
    __tablename__ = "certificates"

    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), primary_key=True)
    number: Mapped[str] = mapped_column(String(40), unique=True)
    released_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    released_by_id: Mapped[int] = mapped_column(ForeignKey("staff.id"))
    document: Mapped[dict] = mapped_column(JSONB)
