from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_list_issues_and_not_found():
    res = client.get("/api/issues")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

    missing = client.get("/api/issues/999999")
    assert missing.status_code == 404

def test_create_issue_invalid_payload():
    res = client.post("/api/issues", json={"title": ""})
    assert res.status_code in (400, 422)
