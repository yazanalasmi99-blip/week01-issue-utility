# Week 03: Backend and database

## Setup (Python 3.12)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```
Tables are created on startup. Without `DATABASE_URL` a local SQLite file is used. Interactive docs: `/docs`.

Models: `backend/models.py` (storage), `backend/schemas.py` (requests and responses). The server controls `id`, `reporter_id`, `category`, `confidence` and `created_at`.

## Recorded requests and responses (local SQLite)
### GET /health
Response 200: `{"status":"ok","model_loaded":true,"database":"sqlite"}`

### POST /api/register
Request: `{"username": "demo", "password": "<8+ characters>"}`
Response 201: `{"id":1}`

### POST /api/issues
Request: `{"title": "Login bug", "priority": "high"}`
Response 201: `{"id":1,"title":"Login bug","priority":"high","status":"open","reporter_id":1,"assignee_id":null,"category":"auth","confidence":0.341,"category_confirmed":false,"created_at":"2027-01-01T23:59:55.380545"}`

### GET /api/issues
Response 200: `[{"id":1,"title":"Login bug","priority":"high","status":"open","reporter_id":1,"assignee_id":null,"category":"auth","confidence":0.341,"category_confirmed":false,"created_at":"2027-01-01T23:59:55.380545"}]`

### PATCH /api/issues/1
Request: `{"status": "closed"}`
Response 200: `{"id":1,"title":"Login bug","priority":"high","status":"closed","reporter_id":1,"assignee_id":null,"category":"auth","confidence":0.341,"category_confirmed":false,"created_at":"2027-01-01T23:59:55.380545"}`

### POST /api/issues
Request: `{"title": ""}`
Response 422: `{"detail":[{"type":"string_too_short","loc":["body","title"],"msg":"String should have at least 1 character","input":"","ctx":{"min_length":1}}]}`

### GET /api/issues/999999
Response 404: `{"detail":"Issue not found"}`

## After restarting the app

### GET /api/issues/1
Response 200: `{"id":1,"title":"Login bug","priority":"high","status":"closed","reporter_id":1,"assignee_id":null,"category":"auth","confidence":0.341,"category_confirmed":false,"created_at":"2027-01-01T23:59:55.380545"}`

### DELETE /api/issues/1
Response 204: (empty)

