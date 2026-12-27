# Week 03 - Backend & Database

## Stack
- FastAPI (`backend/main.py`)
- SQLAlchemy 2.x + SQLite (`backend/db.py`, `backend/models.py`)
- Pydantic v2 (`backend/schemas.py`)

## Database Setup & Schema
- Local SQLite database is initialized automatically when FastAPI starts (`backend/db.py`), with `PRAGMA foreign_keys=ON`.
- Tables:
  - `users`: `id`, `username`, `role`
  - `issues`: `id`, `title`, `priority`, `status`, `reporter_id`, `created_at`
  - `issue_events`: `id`, `issue_id`, `action`, `created_at` (with cascade delete)

## Run & Test
```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn backend.main:app --reload --port 8001
```

## Endpoints
- `GET /health`
- `POST /issues`
- `GET /issues`
- `GET /issues/{issue_id}`
- `PATCH /issues/{issue_id}`
- `DELETE /issues/{issue_id}`

## Example Requests & Responses

### 1. Health Check (`GET /health`)
- Response `200 OK`: `{"status":"ok"}`

### 2. Create Issue (`POST /issues`)
- Request body:
```json
{
  "title": "Login bug",
  "priority": "high",
  "status": "open"
}
```
- Response `201 Created`:
```json
{
  "id": 2,
  "title": "Login bug",
  "priority": "high",
  "status": "open",
  "reporter_id": null,
  "created_at": "2026-12-27T00:15:04.684325"
}
```

### 3. List Issues (`GET /issues`)
- Response `200 OK`: list of issue objects (supports query filtering).

### 4. Get Single Issue (`GET /issues/{issue_id}`)
- Valid ID -> `200 OK` with issue JSON.
- Unknown ID (e.g. `999999`) -> `404 Not Found`.

### 5. Update Issue (`PATCH /issues/{issue_id}`)
- Request body example: `{"status": "closed"}` -> `200 OK` with updated issue JSON.

### 6. Delete Issue (`DELETE /issues/{issue_id}`)
- Valid ID -> `200 OK` / `204 No Content` (cascades related `issue_events`).

### 7. Validation Error (`422 Unprocessable Entity`)
- Missing required fields or invalid types on `POST /issues` -> `422` validation error details.
