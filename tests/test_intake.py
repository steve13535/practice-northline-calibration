def test_liveness(client):
    assert client.get("/health/live").json() == {"status": "up"}


def test_catalogue_requires_staff(client):
    response = client.get("/api/v1/customers")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_tag_is_normalised_and_unique_per_customer(client, case):
    payload = {
        "customer_id": case.customer_id,
        "asset_tag": "  tc-98 ",
        "serial_number": "775",
        "description": "Probe",
        "unit": "C",
        "tolerance": "0.25",
    }
    created = client.post("/api/v1/instruments", json=payload, headers=case.headers["desk"])
    assert created.status_code == 201
    assert created.json()["asset_tag"] == "TC-98"
    assert (
        client.post("/api/v1/instruments", json=payload, headers=case.headers["desk"]).status_code
        == 409
    )


def test_two_open_visits_for_one_instrument_are_rejected(client, case, booked):
    response = client.post(
        "/api/v1/jobs",
        json={"instrument_id": case.instrument_id, "intake_note": "Second delivery"},
        headers=case.headers["desk"],
    )
    assert response.status_code == 409


def test_cancel_releases_slot_and_keeps_reason(client, case, booked):
    base = f"/api/v1/jobs/{booked}"
    response = client.post(
        base + "/cancel", json={"reason": "Customer collected"}, headers=case.headers["desk"]
    )
    assert response.json()["state"] == "cancelled"
    events = client.get(base + "/events", headers=case.headers["desk"]).json()
    assert [e["state"] for e in events] == ["received", "cancelled"]
    assert events[-1]["note"] == "Customer collected"
    second = client.post(
        "/api/v1/jobs",
        json={"instrument_id": case.instrument_id, "intake_note": "Returned next week"},
        headers=case.headers["desk"],
    )
    assert second.status_code == 201


def test_only_a_technician_can_claim_a_job(client, case, booked):
    path = f"/api/v1/jobs/{booked}/start"
    assert client.post(path, headers=case.headers["desk"]).status_code == 403
    assert client.post(path, headers=case.headers["bench"]).status_code == 200
    assert client.post(path, headers=case.headers["peer"]).status_code == 409


def test_paper_result_belongs_to_assigned_technician(client, case, booked):
    base = f"/api/v1/jobs/{booked}"
    client.post(base + "/start", headers=case.headers["bench"]).raise_for_status()
    payload = {"outcome": "pass", "paper_reference": "BOOK-77"}
    assert (
        client.post(base + "/complete", json=payload, headers=case.headers["peer"]).status_code
        == 403
    )
    result = client.post(base + "/complete", json=payload, headers=case.headers["bench"])
    assert result.json()["outcome"] == "pass"
    assert result.json()["paper_reference"] == "BOOK-77"
