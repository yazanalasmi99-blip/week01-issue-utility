# Week 08: Final Capstone Delivery (release v1.0.0)

Live: https://week01-issue-utility.onrender.com

## 1. Requirements audit
| Requirement | Implemented in | Evidence |
|---|---|---|
| FR-01 load and validate JSON | `src/processor.py` | `python -m src.main` |
| FR-02 lookup by ID | `src/processor.py` | `python -m src.main` |
| FR-03 search and summary | `src/processor.py`, web search box | `screen/filter.png` |
| FR-04 sort by priority | `src/processor.py` | `python -m src.main` |
| FR-05 API, persistence, multi-user | `backend/` | `tests/test_api.py`, `before.png`, `after.png`, `deploy.png` |
| Create, edit, change status | `backend/main.py` | `screen/create.png`, `edit.png`, `status.png` |
| Category prediction | `backend/ai.py` | `prediction.png` |
| Duplicate suggestions | `backend/ai.py` | `duplicate.png` |
| Access control | `backend/auth.py` | `tests/security_check.py` |

## 2. Architecture
```mermaid
flowchart LR
  B[Browser] -->|HTTPS| A[FastAPI on Render]
  A --> T[Jinja2 templates]
  A --> M[TF-IDF model and similarity]
  A --> D[(Neon PostgreSQL)]
```

## 3. Database
```mermaid
erDiagram
  di_users ||--o{ di_issues : reports
  di_users |o--o{ di_issues : assigned
  di_issues ||--o{ di_issue_events : has
  di_users { int id string username string password_hash string role }
  di_issues { int id string title string priority string status int reporter_id int assignee_id string category float confidence bool category_confirmed datetime created_at }
  di_issue_events { int id int issue_id string action datetime created_at }
```

## 4. API
| Method | Path | Notes |
|---|---|---|
| GET | `/health` | public |
| POST | `/api/register` | sets the session cookie |
| GET, POST | `/api/issues` | login required; filters `status`, `priority` |
| GET | `/api/issues/{id}` | login required |
| PATCH, DELETE | `/api/issues/{id}` | reporter, assignee or admin |

Errors: 401 not logged in, 403 not allowed, 404 not found, 409 username taken, 422 invalid input.

## 5. Model evaluation
100 synthetic titles, stratified 75/25, seed 42. TF-IDF + Logistic Regression: accuracy 0.48, macro F1 0.41. Baseline: 0.20 and 0.07. Details: `ml/metrics.json`.
Duplicate threshold 0.2: precision 0.89, recall 0.80 on 20 pairs (optimistic, same pairs used to choose it).

## 6. Test results (fresh clone, local SQLite, Python 3.12)
`PYTHONPATH=. pytest -q`: 5 passed.

| Security check | Status | Result |
|---|---|---|
| Empty title | 422 | rejected |
| Script in title | 200 | escaped |
| SQL injection string | 201 | stored as text |
| Edit another user's issue | 403 | denied |
| Delete without login | 401 | denied |

## 7. Deployment
Render web service connected to `main` (auto-deploy).
- Build: `pip install -r requirements.txt`
- Start: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
- Environment: `DATABASE_URL` (Neon), `SECRET_KEY`, optional `ADMIN_USERNAME`
- Free plan: the first request after inactivity may take a minute.

## 8. Contribution record
Individual project by Yazan Alasmi. History: https://github.com/yazanalasmi99-blip/week01-issue-utility/commits/main
Parts of the code, data and documentation were prepared with AI assistance (Claude).

## 9. Demonstration script
1. Open `/health`.
2. Register, then create "Login button does not work".
3. Change its status to `in_progress`.
4. Search "login" and filter by status.
5. Show the predicted category and confirm it.
6. Create "The login button is not working" and show the duplicate suggestion.
7. In a private window, register a second user and try to edit the first issue (denied, 403).

## 10. Limitations and future work
- Low model accuracy; synthetic, small dataset.
- No CSRF token and no login rate limit.
- All logged-in users can read all issues.
- No database migrations. Response times on the live site were not measured.
- Future: more data, rate limiting, migrations.
