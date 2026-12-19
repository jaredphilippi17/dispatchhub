import pytest

from app import models
from tests.helpers import assign, new_driver, new_job, new_vehicle, set_status


def test_assign_marks_job_assigned_and_driver_busy(
    client, dispatcher_headers, customer, driver, vehicle
):
    job = new_job(client, dispatcher_headers, customer["id"])

    res = assign(client, dispatcher_headers, job["id"], driver["id"], vehicle["id"])

    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "assigned"
    assert body["driver_id"] == driver["id"]
    assert body["vehicle_id"] == vehicle["id"]
    driver_after = client.get(f"/drivers/{driver['id']}", headers=dispatcher_headers).json()
    assert driver_after["status"] == "on_job"


def test_busy_driver_cannot_take_a_second_job(client, dispatcher_headers, customer, driver):
    first = new_job(client, dispatcher_headers, customer["id"])
    second = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, first["id"], driver["id"])

    res = assign(client, dispatcher_headers, second["id"], driver["id"])

    assert res.status_code == 409
    assert "not available" in res.json()["detail"]


def test_only_pending_jobs_can_be_assigned(client, dispatcher_headers, customer, driver):
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], driver["id"])
    other_driver = new_driver(client, dispatcher_headers, name="Kim")

    res = assign(client, dispatcher_headers, job["id"], other_driver["id"])

    assert res.status_code == 409


def test_vehicle_cannot_be_on_two_active_jobs(client, dispatcher_headers, customer, vehicle):
    driver_a = new_driver(client, dispatcher_headers, name="Sam")
    driver_b = new_driver(client, dispatcher_headers, name="Kim")
    first = new_job(client, dispatcher_headers, customer["id"])
    second = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, first["id"], driver_a["id"], vehicle["id"])

    res = assign(client, dispatcher_headers, second["id"], driver_b["id"], vehicle["id"])

    assert res.status_code == 409
    assert "Vehicle" in res.json()["detail"]


def test_inactive_vehicle_cannot_be_assigned(
    client, db, dispatcher_headers, customer, driver, vehicle
):
    record = db.get(models.Vehicle, vehicle["id"])
    record.is_active = False
    db.commit()
    job = new_job(client, dispatcher_headers, customer["id"])

    res = assign(client, dispatcher_headers, job["id"], driver["id"], vehicle["id"])

    assert res.status_code == 409
    assert "not active" in res.json()["detail"]


def test_assigning_unknown_job_returns_404(client, dispatcher_headers, driver):
    assert assign(client, dispatcher_headers, 9999, driver["id"]).status_code == 404


@pytest.mark.parametrize("target", ["delivered", "pending", "assigned"])
def test_assigned_job_only_moves_to_en_route_or_cancelled(
    client, dispatcher_headers, customer, driver, target
):
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], driver["id"])

    res = set_status(client, dispatcher_headers, job["id"], target)

    assert res.status_code == 409


def test_full_delivery_flow_frees_the_driver(client, dispatcher_headers, customer, driver):
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], driver["id"])

    assert set_status(client, dispatcher_headers, job["id"], "en_route").status_code == 200
    res = set_status(client, dispatcher_headers, job["id"], "delivered")

    assert res.status_code == 200
    assert res.json()["status"] == "delivered"
    driver_after = client.get(f"/drivers/{driver['id']}", headers=dispatcher_headers).json()
    assert driver_after["status"] == "available"


@pytest.mark.parametrize(
    "target", ["pending", "assigned", "en_route", "delivered", "cancelled"]
)
def test_delivered_job_is_final(client, dispatcher_headers, customer, driver, target):
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], driver["id"])
    set_status(client, dispatcher_headers, job["id"], "en_route")
    set_status(client, dispatcher_headers, job["id"], "delivered")

    res = set_status(client, dispatcher_headers, job["id"], target)

    assert res.status_code == 409


def test_cancelling_frees_the_driver(client, dispatcher_headers, customer, driver):
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], driver["id"])

    res = set_status(client, dispatcher_headers, job["id"], "cancelled")

    assert res.status_code == 200
    driver_after = client.get(f"/drivers/{driver['id']}", headers=dispatcher_headers).json()
    assert driver_after["status"] == "available"


def test_unassign_returns_job_to_pending(client, dispatcher_headers, customer, driver, vehicle):
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], driver["id"], vehicle["id"])

    res = client.post(f"/jobs/{job['id']}/unassign", headers=dispatcher_headers)

    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "pending"
    assert body["driver_id"] is None
    assert body["vehicle_id"] is None
    driver_after = client.get(f"/drivers/{driver['id']}", headers=dispatcher_headers).json()
    assert driver_after["status"] == "available"