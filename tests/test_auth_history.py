from tests.test_prediction import VALID_DIABETES


def _register_and_login(client, username="budi", email="budi@example.com", password="password123"):
    client.post(
        "/api/auth/register",
        json={"username": username, "email": email, "password": password},
    )
    return client.post("/api/auth/login", json={"username": username, "password": password})


def test_register_and_login(client):
    resp = _register_and_login(client)
    assert resp.status_code == 200
    assert resp.get_json()["success"] is True


def test_login_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={"username": "budi2", "email": "budi2@example.com", "password": "password123"},
    )
    resp = client.post("/api/auth/login", json={"username": "budi2", "password": "salah"})
    assert resp.status_code == 401


def test_history_requires_login(client):
    resp = client.get("/api/history")
    assert resp.status_code == 401
    assert resp.get_json()["error"]["code"] == "AUTH_REQUIRED"


def test_prediction_saved_to_history_when_logged_in(client):
    _register_and_login(client, username="citra", email="citra@example.com")
    client.post("/api/predict/diabetes", json=VALID_DIABETES)

    resp = client.get("/api/history")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert len(data["history"]) == 1
    assert data["history"][0]["disease"] == "diabetes"
