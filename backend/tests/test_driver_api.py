from tests.helpers import assign, new_job


def test_driver_sees_only_their_own_jobs(client, dispatcher_headers, customer, driver_with_login):
    sam, sam_headers = driver_with_login("Sam", "sam@test.dev")
    kim, _ = driver_with_login("Kim", "kim@test.dev")
    sams_job = new_job(client, dispatcher_headers, customer["id"])
    kims_job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, sams_job["id"], sam["id"])
    assign(client, dispatcher_headers, kims_job["id"], kim["id"])

    res = client.get("/me/jobs", headers=sam_headers)

    assert res.status_code == 200
    assert [j["id"] for j in res.json()] == [sams_job["id"]]


def test_driver_can_start_their_own_job(client, dispatcher_headers, customer, driver_with_login):
    sam, sam_headers = driver_with_login("Sam", "sam@test.dev")
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], sam["id"])

    res = client.post(
        f"/me/jobs/{job['id']}/status", json={"status": "en_route"}, headers=sam_headers
    )

    assert res.status_code == 200
    assert res.json()["status"] == "en_route"


def test_driver_cannot_set_dispatcher_only_statuses(
    client, dispatcher_headers, customer, driver_with_login
):
    sam, sam_headers = driver_with_login("Sam", "sam@test.dev")
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], sam["id"])

    res = client.post(
        f"/me/jobs/{job['id']}/status", json={"status": "cancelled"}, headers=sam_headers
    )

    assert res.status_code == 403


def test_driver_cannot_touch_another_drivers_job(
    client, dispatcher_headers, customer, driver_with_login
):
    sam, _ = driver_with_login("Sam", "sam@test.dev")
    _, kim_headers = driver_with_login("Kim", "kim@test.dev")
    job = new_job(client, dispatcher_headers, customer["id"])
    assign(client, dispatcher_headers, job["id"], sam["id"])

    res = client.post(
        f"/me/jobs/{job['id']}/status", json={"status": "en_route"}, headers=kim_headers
    )

    assert res.status_code == 404