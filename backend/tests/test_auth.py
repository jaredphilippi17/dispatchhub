from tests.conftest import PASSWORD


def test_login_returns_token(client, dispatcher_headers):
    res = client.post(
        "/auth/login", data={"username": "boss@test.dev", "password": PASSWORD}
    )
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"


def test_login_with_wrong_password_fails(client, dispatcher_headers):
    res = client.post(
        "/auth/login", data={"username": "boss@test.dev", "password": "wrong-password"}
    )
    assert res.status_code == 401


def test_protected_endpoint_requires_token(client):
    assert client.get("/customers").status_code == 401


def test_me_returns_current_user(client, dispatcher_headers):
    res = client.get("/auth/me", headers=dispatcher_headers)
    assert res.status_code == 200
    assert res.json()["email"] == "boss@test.dev"
    assert res.json()["role"] == "dispatcher"
    assert "hashed_password" not in res.json()


def test_driver_cannot_use_dispatcher_endpoints(client, driver_with_login):
    _, headers = driver_with_login("Sam", "sam@test.dev")
    assert client.get("/customers", headers=headers).status_code == 403
    assert client.get("/jobs", headers=headers).status_code == 403


def test_driver_user_requires_driver_id(client, dispatcher_headers):
    res = client.post(
        "/users",
        json={"email": "x@test.dev", "password": "password123", "role": "driver"},
        headers=dispatcher_headers,
    )
    assert res.status_code == 422