# Python Issue-Processing Utility (Week 01 Task)

- Student: Yazan Waheed Alasmi
- GitHub Username: yazanalasmi99-blip

## How to Run
python3 -m src.main

## Big-O Note
find_by_id(issue_id) runs in O(1) average time using a Python dictionary (self.by_id).
## Week 02 — Requirements and Design
- Student: يزن وحيد العاسمي (`yazanalasmi99-blip`), Instructor/Collaborator: `GhostReaperXX`
- Run locally: `python3 -m src.main`
- Docs: [SRS](docs/week02/SRS.md), [Backlog](docs/week02/BACKLOG_AND_STORIES.md), [Mapping](docs/week02/REQUIREMENTS_MAPPING.md), [Diagrams](docs/week02/DIAGRAMS.md)

## Week 03 — Backend and Database

- Stack: FastAPI, SQLAlchemy 2.x, SQLite, Pydantic v2
- Run locally: `python3 -m uvicorn backend.main:app --reload --port 8001`
- Docs: [Week 03 README](docs/week03/README.md)

## Week 04 — Full-Stack Jinja2 UI
- Templates & Styles: `templates/` (`base.html`, `index.html`, `issue_form.html`, `issue_detail.html`), `static/style.css`
- UI Routes: `/`, `/issues/new`, `/issues/{id}`, update, delete (API under `/api/issues`)
- Docs: [Week 04 README](docs/week04/README.md)

## Week 05 — Applied Machine Learning
- Dataset & Script: `ml/data/issues_dataset.csv`, `ml/train.py` (`python3 ml/train.py`)
- Metrics & Error Analysis: `ml/metrics.json` (TF-IDF + Logistic Regression vs. baseline)
- Docs: [Week 05 README](docs/week05/README.md)

## Week 07 — Testing and Free Deployment
- Tests: `tests/test_health.py`, `tests/test_api.py` (`PYTHONPATH=. pytest -q`)
- CI: `.github/workflows/tests.yml` (GitHub Actions on `push` and `pull_request` to `main`)
- Docs: [Week 07 README](docs/week07/README.md)

## Week 04 screenshots
- [create](screen/create.png), [edit](screen/edit.png), [status](screen/status.png), [filter](screen/filter.png)

## Week 06: Secure AI Integration
- Argon2 login, access rule (reporter, assignee or admin), category prediction with confirmation, duplicate suggestions
- Set `SECRET_KEY` (see `.env.example`). Docs: [Week 06](docs/week06/README.md)

## Known limits
- Data is stored in local SQLite, not Neon yet, so it is lost when Render restarts.
- Model accuracy is low (48% on 25 held-out fictional titles); a person must confirm the category.
- No separate CSRF token (the session cookie is SameSite=Strict) and no login rate limit.
- Anyone logged in can read all issues.
