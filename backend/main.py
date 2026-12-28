from __future__ import annotations
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.db import Base, engine, get_db
from backend.models import Issue, IssueEvent, User
from backend.schemas import IssueCreate, IssueResponse, IssueUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Issue Management API", version="0.3.0")


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"status": "ok", "docs": "/docs", "health": "/health"}


@app.post("/api/issues", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
def create_issue(payload: IssueCreate, db: Session = Depends(get_db)):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")

    if payload.reporter_id is not None:
        reporter = db.query(User).filter(User.id == payload.reporter_id).first()
        if reporter is None:
            raise HTTPException(status_code=404, detail="Reporter not found")

    issue = Issue(
        title=title,
        priority=payload.priority,
        status=payload.status,
        reporter_id=payload.reporter_id,
    )
    db.add(issue)
    try:
        db.flush()
        db.add(IssueEvent(issue_id=issue.id, action="created"))
        db.commit()
        db.refresh(issue)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")
    return issue


@app.get("/api/issues", response_model=List[IssueResponse])
def list_issues(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Issue)
    if status_filter is not None:
        query = query.filter(Issue.status == status_filter)
    if priority is not None:
        query = query.filter(Issue.priority == priority)
    return query.order_by(Issue.id.asc()).all()


@app.get("/api/issues/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


@app.patch("/api/issues/{issue_id}", response_model=IssueResponse)
def update_issue(
    issue_id: int,
    payload: IssueUpdate,
    db: Session = Depends(get_db),
):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")

    changed = False
    if payload.title is not None:
        title = payload.title.strip()
        if not title:
            raise HTTPException(status_code=422, detail="Title cannot be blank")
        issue.title = title
        changed = True
    if payload.priority is not None:
        issue.priority = payload.priority
        changed = True
    if payload.status is not None:
        issue.status = payload.status
        changed = True

    if changed:
        db.add(IssueEvent(issue_id=issue.id, action="updated"))
        db.commit()
        db.refresh(issue)
    return issue


@app.delete("/api/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    db.delete(issue)
    db.commit()
    return None

# --- Week 04 Full-Stack Web Routes ---
from fastapi import Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from backend.db import SessionLocal
from backend.models import Issue

templates = Jinja2Templates(directory="templates")
if not any(getattr(r, "path", None) == "/static" for r in app.routes):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def ui_index(request: Request, q: str | None = None, status: str | None = None, priority: str | None = None, msg: str | None = None, msg_type: str = "info"):
    db = SessionLocal()
    try:
        query = db.query(Issue)
        if q:
            query = query.filter(Issue.title.ilike(f"%{q.strip()}%"))
        if status:
            query = query.filter(Issue.status == status)
        if priority:
            query = query.filter(Issue.priority == priority)
        issues = query.order_by(Issue.id.desc()).all()
        return templates.TemplateResponse("index.html", {"request": request, "issues": issues, "q": q, "status": status, "priority": priority, "message": msg, "message_type": msg_type})
    finally:
        db.close()

@app.get("/issues/new", response_class=HTMLResponse)
def ui_new_issue(request: Request):
    return templates.TemplateResponse("issue_form.html", {"request": request, "form": None, "error": None})

@app.post("/issues/new", response_class=HTMLResponse)
def ui_create_issue(request: Request, title: str = Form(...), priority: str = Form("medium"), status: str = Form("open")):
    clean_title = title.strip()
    if not clean_title:
        return templates.TemplateResponse("issue_form.html", {"request": request, "form": {"title": title, "priority": priority, "status": status}, "error": "Title is required."}, status_code=422)
    db = SessionLocal()
    try:
        issue = Issue(title=clean_title, priority=priority, status=status)
        db.add(issue)
        db.commit()
        db.refresh(issue)
        return RedirectResponse(url=f"/issues/{issue.id}?msg=Issue+created&msg_type=success", status_code=303)
    except Exception:
        db.rollback()
        return templates.TemplateResponse("issue_form.html", {"request": request, "form": {"title": title, "priority": priority, "status": status}, "error": "Failed to save issue."}, status_code=400)
    finally:
        db.close()

@app.get("/issues/{issue_id}", response_class=HTMLResponse)
def ui_issue_detail(request: Request, issue_id: int, msg: str | None = None, msg_type: str = "info"):
    db = SessionLocal()
    try:
        issue = db.query(Issue).filter(Issue.id == issue_id).first()
        if not issue:
            return templates.TemplateResponse("index.html", {"request": request, "issues": db.query(Issue).order_by(Issue.id.desc()).all(), "message": f"Issue #{issue_id} not found.", "message_type": "warning"}, status_code=404)
        return templates.TemplateResponse("issue_detail.html", {"request": request, "issue": issue, "message": msg, "message_type": msg_type, "error": None})
    finally:
        db.close()

@app.post("/issues/{issue_id}/update", response_class=HTMLResponse)
def ui_update_issue(request: Request, issue_id: int, title: str = Form(...), priority: str = Form(...), status: str = Form(...)):
    db = SessionLocal()
    try:
        issue = db.query(Issue).filter(Issue.id == issue_id).first()
        if not issue:
            return RedirectResponse(url="/?msg=Issue+not+found&msg_type=warning", status_code=303)
        clean_title = title.strip()
        if not clean_title:
            return templates.TemplateResponse("issue_detail.html", {"request": request, "issue": issue, "error": "Title cannot be empty."}, status_code=422)
        issue.title = clean_title
        issue.priority = priority
        issue.status = status
        db.commit()
        return RedirectResponse(url=f"/issues/{issue_id}?msg=Issue+updated&msg_type=success", status_code=303)
    except Exception:
        db.rollback()
        return RedirectResponse(url=f"/issues/{issue_id}?msg=Update+failed&msg_type=danger", status_code=303)
    finally:
        db.close()

@app.post("/issues/{issue_id}/delete")
def ui_delete_issue(issue_id: int):
    db = SessionLocal()
    try:
        issue = db.query(Issue).filter(Issue.id == issue_id).first()
        if issue:
            db.delete(issue)
            db.commit()
            return RedirectResponse(url="/?msg=Issue+deleted&msg_type=success", status_code=303)
        return RedirectResponse(url="/?msg=Issue+not+found&msg_type=warning", status_code=303)
    except Exception:
        db.rollback()
        return RedirectResponse(url=f"/issues/{issue_id}?msg=Delete+failed&msg_type=danger", status_code=303)
    finally:
        db.close()
