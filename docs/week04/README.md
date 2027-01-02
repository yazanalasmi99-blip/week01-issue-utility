# Week 04: Full-stack web UI

Jinja2 templates with a shared layout (`templates/base.html`), Bootstrap 5 and `static/style.css`, connected to the same database as the API.

## Run (Python 3.12)
```bash
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```
Open http://127.0.0.1:8000 and register.

## Pages
| Page | Route |
|---|---|
| Login and register | `/login` |
| List, search and filter | `/` |
| Create | `/issues/new` |
| Details, edit, status, delete | `/issues/{id}` |

Feedback: success messages after create and update, error messages on login and create, and an empty state when nothing matches.

## Screenshots
![create](../../screen/create.png)
![edit](../../screen/edit.png)
![status](../../screen/status.png)
![filter](../../screen/filter.png)

## Known limits
- A refused or invalid update shows a plain JSON error, not a styled page.
- The search and filter fields have no visible labels.
