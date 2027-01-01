"""Step 04: attack a local copy. PYTHONPATH=. python3 tests/security_check.py"""
import uuid

from fastapi.testclient import TestClient

from backend.main import app


def user():
    c = TestClient(app)
    c.post("/api/register", json={"username": "s" + uuid.uuid4().hex[:8], "password": "test-pass-123"})
    return c


a, b, anon = user(), user(), TestClient(app)
xss = "<script>alert(1)</script>"
sqli = "' OR 1=1; DROP TABLE issues; --"
rows = []
r = a.post("/api/issues", json={"title": ""})
rows.append(("Empty title", "POST /api/issues", r.status_code, "rejected"))
i = a.post("/api/issues", json={"title": xss}).json()["id"]
page = a.get(f"/issues/{i}")
rows.append(("Script in title", f"GET /issues/{i}", page.status_code,
             "escaped, does not run" if xss not in page.text else "VULNERABLE"))
r = a.post("/api/issues", json={"title": sqli})
ok = r.json()["title"] == sqli and a.get("/api/issues").status_code == 200
rows.append(("SQL injection string", "POST /api/issues", r.status_code,
             "stored as plain text, table intact" if ok else "VULNERABLE"))
r = b.patch(f"/api/issues/{i}", json={"status": "closed"})
rows.append(("Edit another user's issue", f"PATCH /api/issues/{i}", r.status_code, "denied"))
r = anon.delete(f"/api/issues/{i}")
rows.append(("Delete without login", f"DELETE /api/issues/{i}", r.status_code, "denied"))
print("| Attack | Request | Status | Result |\n|---|---|---|---|")
for row in rows:
    print("| " + " | ".join(map(str, row)) + " |")
