import uuid

import pytest

from backend.demo import DEMO_DATABASE_PATH
import backend.demo as demo_module


@pytest.fixture(autouse=True)
def isolated_demo_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        demo_module,
        "DEMO_DATABASE_PATH",
        tmp_path / "public-demo.db",
    )


def test_public_demo_dashboard_requires_no_login(client):
    response = client.get("/demo/dashboard")

    assert response.status_code == 200
    data = response.json()
    assert data["total_slots"] == 15
    assert len(data["slots"]) == 15
    assert len(data["vehicles"]) == 2
    assert all(slot["status"] in {"AVAILABLE", "OCCUPIED"} for slot in data["slots"])


def test_demo_parking_and_checkout_do_not_require_admin_auth(client, auth_headers):
    plate = f"TS09AB{uuid.uuid4().int % 10000:04d}"

    admin_before = client.get(
        "/parking-slots",
        headers=auth_headers,
    ).json()["slots"]

    parked = client.post(
        "/demo/parking",
        json={
            "license_plate": plate,
            "vehicle_type": "CAR",
        },
    )
    assert parked.status_code == 200
    assert parked.json()["parking_session"]["license_plate"] == plate

    demo_dashboard = client.get("/demo/dashboard").json()
    assert any(
        vehicle["license_plate"] == plate
        for vehicle in demo_dashboard["vehicles"]
    )

    checked_out = client.post(
        "/demo/checkout",
        json={"license_plate": plate},
    )
    assert checked_out.status_code == 200
    assert checked_out.json()["receipt"]["payment_status"] == "PAID"

    final_demo = client.get("/demo/dashboard").json()
    assert not any(
        vehicle["license_plate"] == plate
        for vehicle in final_demo["vehicles"]
    )
    assert any(
        record["license_plate"] == plate
        for record in final_demo["history"]
    )

    admin_after = client.get(
        "/parking-slots",
        headers=auth_headers,
    ).json()["slots"]

    assert admin_after == admin_before
