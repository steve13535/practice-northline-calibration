from datetime import date

import pytest

from northline.models import Customer
from northline.services.certificates import next_service_date


@pytest.mark.parametrize(("sample", "expected"), [("10.0500", "pass"), ("9.9499", "fail")])
def test_release_preserves_the_result_and_snapshot(client, case, db, booked, sample, expected):
    path = f"/api/v1/jobs/{booked}"
    client.post(path + "/start", headers=case.headers["bench"]).raise_for_status()
    data = {
        "readings": [
            {"label": "Low", "nominal": "0", "observed": "0"},
            {"label": "High", "nominal": "10", "observed": sample},
        ]
    }
    result = client.post(path + "/complete", json=data, headers=case.headers["bench"])
    assert result.json()["state"] == "awaiting_review"
    assert result.json()["outcome"] == expected
    assert client.get(path + "/certificate", headers=case.headers["desk"]).status_code == 404
    assert client.post(path + "/release", headers=case.headers["bench"]).status_code == 403
    response = client.post(path + "/release", headers=case.headers["release"])
    assert response.status_code == 201, response.text
    original = response.json()
    assert original["document"]["outcome"] == expected
    assert bool(original["document"]["next_due_on"]) == (expected == "pass")
    assert [r["label"] for r in original["document"]["readings"]] == ["Low", "High"]
    assert client.post(path + "/release", headers=case.headers["release"]).status_code == 409
    db.get(Customer, case.customer_id).name = "New trading name"
    db.commit()
    fetched = client.get("/api/v1/certificates/" + original["number"], headers=case.headers["desk"])
    assert fetched.json() == original


def test_unfinished_job_cannot_issue_certificate(client, case, booked):
    assert (
        client.post(f"/api/v1/jobs/{booked}/release", headers=case.headers["release"]).status_code
        == 409
    )


def test_empty_measurement_sheet_keeps_job_on_bench(client, case, booked):
    base = f"/api/v1/jobs/{booked}"
    client.post(base + "/start", headers=case.headers["bench"]).raise_for_status()
    assert (
        client.post(
            base + "/complete", json={"readings": []}, headers=case.headers["bench"]
        ).status_code
        == 422
    )
    assert client.get(base, headers=case.headers["desk"]).json()["state"] == "on_bench"


@pytest.mark.parametrize(
    ("performed", "months", "due"),
    [
        (date(2024, 2, 29), 12, date(2025, 2, 28)),
        (date(2026, 12, 31), 2, date(2027, 2, 28)),
        (date(2027, 5, 10), 6, date(2027, 11, 10)),
    ],
)
def test_calendar_interval(performed, months, due):
    assert next_service_date(performed, months) == due
