# Week 03 — Backend & Database

## Stack
- FastAPI (`backend/main.py`)
- SQLAlchemy 2.x + SQLite (`backend/db.py`, `backend/models.py`)
- Pydantic v2 (`backend/schemas.py`)

## Database Schema
- `users`: `id`, `username`, `role`
- `issues`: `id`, `title`, `priority`, `status`, `reporter_id`, `created_at`
- `issue_events`: `id`, `issue_id`, `action`, `created_at` (with cascade delete)

## Run & Test
```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn backend.main:app --reload --port 8001

## Endpoints
- GET /health
- POST /issues
- GET /issues
- GET /issues/{issue_id}
- PATCH /issues/{issue_id}
- DELETE /issues/{issue_id}
