from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=140)]
Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
Reference = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
Unit = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=16)]
Tolerance = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=4)]
Interval = Annotated[int, Field(ge=1, le=60)]
Outcome = Literal["pass", "fail"]
State = Literal["received", "on_bench", "awaiting_review", "closed", "cancelled"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class View(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CustomerView(View):
    id: int
    code: str
    name: str


class InstrumentCreate(Input):
    customer_id: int = Field(gt=0)
    asset_tag: Tag
    serial_number: Reference
    description: Name
    unit: Unit
    tolerance: Tolerance
    interval_months: Interval = 12


class InstrumentView(View):
    id: int
    customer_id: int
    asset_tag: str
    serial_number: str
    description: str
    unit: str
    tolerance: Decimal
    interval_months: int
    next_due_on: date | None


Priority = Literal["standard", "expedite"]


class Booking(Input):
    priority: Priority = "standard"
    target_on: date | None = None
    instrument_id: int = Field(gt=0)
    customer_ref: Reference | None = None
    intake_note: Note


class PaperCompletion(Input):
    outcome: Outcome
    paper_reference: Reference
    note: Note | None = None


class Reason(Input):
    reason: Note


class JobView(View):
    priority: Priority
    target_on: date | None
    id: int
    instrument_id: int
    state: State
    received_at: datetime
    received_by_id: int
    assigned_to_id: int | None
    customer_ref: str | None
    intake_note: str
    unit: str
    tolerance: Decimal
    completed_at: datetime | None
    outcome: Outcome | None
    paper_reference: str | None


class EventView(View):
    id: int
    state: str
    occurred_at: datetime
    actor_id: int
    note: str | None


Magnitude = Annotated[Decimal, Field(max_digits=12, decimal_places=4)]


class Measurement(Input):
    label: Reference
    nominal: Magnitude
    observed: Magnitude


class DigitalCompletion(Input):
    readings: list[Measurement] = Field(min_length=1, max_length=32)
    note: Note | None = None


class ReadingView(View):
    position: int
    label: str
    nominal: Decimal
    observed: Decimal


class CertificateBody(View):
    customer: str
    asset_tag: str
    serial_number: str
    description: str
    unit: str
    tolerance: Decimal
    outcome: Outcome
    performed_on: date
    next_due_on: date | None
    technician: str
    released_by: str
    paper_reference: str | None
    readings: list[ReadingView]


class CertificateView(View):
    job_id: int
    number: str
    released_at: datetime
    document: CertificateBody


class BenchItem(View):
    job_id: int
    customer: str
    asset_tag: str
    state: State
    priority: Priority
    target_on: date | None
    late: bool


class RecallItem(View):
    instrument_id: int
    asset_tag: str
    customer_code: str
    customer: str
    serial_number: str
    next_due_on: date


class ServicePlan(Input):
    tolerance: Tolerance
    interval_months: Interval
