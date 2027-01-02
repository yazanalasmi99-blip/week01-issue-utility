# DevInsight AI Lite

A small issue tracker with login, category prediction and duplicate suggestions. Built week by week during field training.

- Student: Yazan Waheed Alasmi (`yazanalasmi99-blip`)
- Instructor / collaborator: `GhostReaperXX`
- Live: https://week01-issue-utility.onrender.com (free plan: the first request may take about a minute)
- Health: https://week01-issue-utility.onrender.com/health
- API docs: https://week01-issue-utility.onrender.com/docs

## Stack
FastAPI, SQLAlchemy, Pydantic, Jinja2, PostgreSQL (Neon) online and SQLite locally, Argon2, scikit-learn, GitHub Actions, Render.

## Run locally (Python 3.12)
```bash
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```
Open http://127.0.0.1:8000 and register. See `.env.example` for `SECRET_KEY`.

Tests: `PYTHONPATH=. pytest -q`

## Work by week
| Week | Topic | Work |
|---|---|---|
| 1 | Python utility | [sample output](docs/week01/README.md), [src](src) (run: `python -m src.main`). `find_by_id` is O(1) on average using a dictionary. |
| 2 | Requirements and design | [SRS](docs/week02/SRS.md), [Backlog](docs/week02/BACKLOG_AND_STORIES.md), [Mapping](docs/week02/REQUIREMENTS_MAPPING.md), [Diagrams](docs/week02/DIAGRAMS.md) |
| 3 | Backend and database | [backend](backend), [notes](docs/week03/README.md) |
| 4 | Web UI | [templates](templates). Screens: [create](screen/create.png), [edit](screen/edit.png), [status](screen/status.png), [filter](screen/filter.png) |
| 5 | Machine learning | [ml](ml), [metrics](ml/metrics.json), [notes](docs/week05/README.md) |
| 6 | Secure AI integration | [notes](docs/week06/README.md). Screens: [prediction](prediction.png), [duplicate](duplicate.png) |
| 7 | Testing and deployment | [tests](tests), [notes](docs/week07/README.md). Proof: [before](before.png), [after](after.png), [deploy](deploy.png) |
| 8 | Final delivery | [Week 08](docs/week08/README.md), release v1.0.1 |

## Known limits
- Model accuracy is low (48% on 25 held-out fictional titles, baseline 20%); a person must confirm the category.
- The dataset is small and synthetic, written with AI assistance.
- No separate CSRF token (the session cookie is SameSite=Strict) and no login rate limit.
- Anyone logged in can read all issues.
