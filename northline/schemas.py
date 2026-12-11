from datetime import datetime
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
State = Literal["received", "on_bench", "closed", "cancelled"]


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


class Booking(Input):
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
