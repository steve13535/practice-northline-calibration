import os
from dataclasses import dataclass

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from northline.access import issue_token
from northline.config import get_session
from northline.main import app
from northline.models import Customer, Instrument, Staff


@pytest.fixture(scope="session")
def test_engine():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.fail(
            "Set TEST_DATABASE_URL to a migrated test database, or use the Compose test service."
        )
    engine = create_engine(url)
    if not inspect(engine).has_table("alembic_version"):
        pytest.fail("Apply the migrations to the test database before running pytest.")
    yield engine
    engine.dispose()


@pytest.fixture
def connection(test_engine):
    with test_engine.connect() as conn:
        transaction = conn.begin()
        try:
            yield conn
        finally:
            transaction.rollback()


@pytest.fixture
def db(connection):
    with Session(
        bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False
    ) as db:
        yield db


@pytest.fixture
def client(connection):
    def session_override():
        with Session(
            bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False
        ) as db:
            yield db

    app.dependency_overrides[get_session] = session_override
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_session)


@dataclass
class DeskCase:
    instrument_id: int
    customer_id: int
    headers: dict[str, dict[str, str]]


@pytest.fixture
def case(db):
    headers = {}
    for login, role in [
        ("test-desk", "desk"),
        ("test-bench", "technician"),
        ("test-peer", "technician"),
        ("test-release", "supervisor"),
    ]:
        person = Staff(login=login, display_name=login, role=role)
        headers[login.removeprefix("test-")] = {"Authorization": f"Bearer {issue_token(person)}"}
        db.add(person)
    customer = Customer(code="FXT", name="Fixture & Gauge Ltd")
    db.add(customer)
    db.flush()
    item = Instrument(
        customer_id=customer.id,
        asset_tag="T-8",
        serial_number="99086",
        description="Dial tester",
        unit="mm",
        tolerance="0.0500",
        interval_months=12,
    )
    db.add(item)
    db.commit()
    return DeskCase(item.id, customer.id, headers)


@pytest.fixture
def booked(client, case):
    response = client.post(
        "/api/v1/jobs",
        json={"instrument_id": case.instrument_id, "intake_note": "Annual inspection"},
        headers=case.headers["desk"],
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]
