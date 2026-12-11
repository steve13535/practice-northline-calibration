def test_release_from_signed_worksheet(client, case, booked):
    base = f"/api/v1/jobs/{booked}"
    client.post(base + "/start", headers=case.headers["bench"]).raise_for_status()
    client.post(
        base + "/complete",
        json={"outcome": "fail", "paper_reference": "PAD-631"},
        headers=case.headers["bench"],
    ).raise_for_status()
    response = client.post(base + "/release", headers=case.headers["release"])
    assert response.status_code == 201
    cert = response.json()["document"]
    assert cert["paper_reference"] == "PAD-631"
    assert cert["readings"] == []
    assert cert["outcome"] == "fail"
    assert cert["next_due_on"] is None
