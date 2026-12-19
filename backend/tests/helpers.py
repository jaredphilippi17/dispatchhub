"""Small helpers that call the API the way a client would."""


def new_customer(client, headers, name="Acme", email="acme@test.dev"):
    res = client.post("/customers", json={"name": name, "email": email}, headers=headers)
    assert res.status_code == 201, res.text
    return res.json()


def new_driver(client, headers, name="Sam"):
    res = client.post("/drivers", json={"name": name}, headers=headers)
    assert res.status_code == 201, res.text
    return res.json()


def new_vehicle(client, headers, plate="ABC-123"):
    res = client.post("/vehicles", json={"plate": plate, "capacity_kg": 1000}, headers=headers)
    assert res.status_code == 201, res.text
    return res.json()


def new_job(client, headers, customer_id, pickup="10 Main St", dropoff="99 Oak Ave"):
    res = client.post(
        "/jobs",
        json={
            "customer_id": customer_id,
            "pickup_address": pickup,
            "dropoff_address": dropoff,
        },
        headers=headers,
    )
    assert res.status_code == 201, res.text
    return res.json()


def assign(client, headers, job_id, driver_id, vehicle_id=None):
    return client.post(
        f"/jobs/{job_id}/assign",
        json={"driver_id": driver_id, "vehicle_id": vehicle_id},
        headers=headers,
    )


def set_status(client, headers, job_id, status):
    return client.post(f"/jobs/{job_id}/status", json={"status": status}, headers=headers)