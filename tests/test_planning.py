from datetime import UTC, datetime, timedelta

from northline.models import Instrument


def test_recall_cutoff_includes_due_date(client, case, db):
    today = datetime.now(UTC).date()
    db.get(Instrument, case.instrument_id).next_due_on = today
    db.commit()
    query = {"through": today.isoformat(), "customer_id": case.customer_id}
    response = client.get("/api/v1/reports/recalls", params=query, headers=case.headers["desk"])
    assert [r["instrument_id"] for r in response.json()] == [case.instrument_id]
    query["through"] = (today - timedelta(days=1)).isoformat()
    assert (
        client.get("/api/v1/reports/recalls", params=query, headers=case.headers["desk"]).json()
        == []
    )


def test_open_visit_retains_intake_tolerance(client, case, booked):
    response = client.put(
        f"/api/v1/instruments/{case.instrument_id}/service-plan",
        json={"tolerance": "0.1", "interval_months": 6},
        headers=case.headers["desk"],
    )
    assert response.status_code == 200
    assert (
        client.get(f"/api/v1/jobs/{booked}", headers=case.headers["desk"]).json()["tolerance"]
        == "0.0500"
    )


def test_standard_service_is_default(client, booked, case):
    job = client.get(f"/api/v1/jobs/{booked}", headers=case.headers["desk"]).json()
    assert job["priority"] == "standard"
    assert job["target_on"] is None
    response = client.get("/api/v1/queues/bench", headers=case.headers["desk"])
    assert any(row["job_id"] == booked and row["late"] is False for row in response.json())
