import uuid

from fastapi.testclient import TestClient

from backend.main import app


def new_user():
    client = TestClient(app)
    name = "u" + uuid.uuid4().hex[:10]
    assert client.post("/api/register", json={"username": name, "password": "test-pass-123"}).status_code == 201
    return client


def test_login_required():
    assert TestClient(app).post("/api/issues", json={"title": "x"}).status_code == 401


def test_invalid_input_and_missing_issue():
    client = new_user()
    assert client.post("/api/issues", json={"title": ""}).status_code == 422
    assert client.get("/api/issues/999999").status_code == 404


def test_only_owner_may_change():
    owner, other = new_user(), new_user()
    issue = owner.post("/api/issues", json={"title": "Login button does not work"}).json()
    assert issue["category"] and issue["confidence"] > 0
    url = f"/api/issues/{issue['id']}"
    assert other.patch(url, json={"status": "closed"}).status_code == 403
    assert owner.patch(url, json={"status": "closed"}).status_code == 200


def test_duplicate_suggestion_is_shown():
    client = new_user()
    title = "Export button crashes " + uuid.uuid4().hex[:6]
    client.post("/api/issues", json={"title": title})
    second = client.post("/api/issues", json={"title": title}).json()
    assert "Possible duplicates" in client.get(f"/issues/{second['id']}").text
