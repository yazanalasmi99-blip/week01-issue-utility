from __future__ import annotations

from typing import List, Optional

from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend import ai
from backend.auth import (ADMIN_USERNAME, COOKIE, current_user, hasher, make_token,
                          require_change, verify_password)
from backend.db import Base, engine, get_db
from backend.models import Issue, IssueEvent, User
from backend.schemas import Credentials, IssueCreate, IssueResponse, IssueUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DevInsight AI Lite", version="0.6.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
CATEGORIES = ["bug", "auth", "ui", "database", "feature"]


@app.exception_handler(HTTPException)
def http_error(request: Request, exc: HTTPException):
    from fastapi.responses import JSONResponse
    is_page = not request.url.path.startswith("/api")
    if is_page and exc.status_code == 401:
        return RedirectResponse("/login", status_code=303)
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


def get_issue_or_404(db: Session, issue_id: int) -> Issue:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


def save_new_issue(db: Session, data: IssueCreate, user: User) -> Issue:
    title = data.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")
    if data.assignee_id and db.get(User, data.assignee_id) is None:
        raise HTTPException(status_code=404, detail="Assignee not found")
    category, confidence = ai.predict(title)
    issue = Issue(title=title, priority=data.priority, status=data.status,
                  reporter_id=user.id, assignee_id=data.assignee_id,
                  category=category, confidence=confidence)
    db.add(issue)
    try:
        db.flush()
        db.add(IssueEvent(issue_id=issue.id, action="created"))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")
    db.refresh(issue)
    return issue


def apply_update(db: Session, issue: Issue, data: IssueUpdate) -> Issue:
    if data.title is not None:
        if not data.title.strip():
            raise HTTPException(status_code=422, detail="Title cannot be blank")
        issue.title = data.title.strip()
    if data.priority is not None:
        issue.priority = data.priority
    if data.status is not None:
        issue.status = data.status
    db.add(IssueEvent(issue_id=issue.id, action="updated"))
    db.commit()
    db.refresh(issue)
    return issue


def create_user(db: Session, data: Credentials) -> User:
    name = data.username.lower()
    if db.query(User).filter(User.username == name).first():
        raise HTTPException(status_code=409, detail="Username already taken")
    user = User(username=name, password_hash=hasher.hash(data.password),
                role="admin" if name == ADMIN_USERNAME else "reporter")
    db.add(user)
    db.commit()
    return user


def signed_in(request: Request, user: User, response):
    response.set_cookie(COOKIE, make_token(user.id), httponly=True, samesite="strict",
                        secure=request.headers.get("x-forwarded-proto") == "https",
                        max_age=8 * 3600)
    return response


@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": ai.model is not None,
            "database": engine.dialect.name}


# ---------- API ----------
@app.post("/api/register", status_code=201)
def api_register(request: Request, data: Credentials, db: Session = Depends(get_db)):
    from fastapi.responses import JSONResponse
    user = create_user(db, data)
    return signed_in(request, user, JSONResponse({"id": user.id}, status_code=201))


@app.post("/api/issues", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
def create_issue(payload: IssueCreate, user: User = Depends(current_user),
                 db: Session = Depends(get_db)):
    return save_new_issue(db, payload, user)


@app.get("/api/issues", response_model=List[IssueResponse])
def list_issues(status_filter: Optional[str] = Query(default=None, alias="status"),
                priority: Optional[str] = None, user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    query = db.query(Issue)
    if status_filter:
        query = query.filter(Issue.status == status_filter)
    if priority:
        query = query.filter(Issue.priority == priority)
    return query.order_by(Issue.id).all()


@app.get("/api/issues/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return get_issue_or_404(db, issue_id)


@app.patch("/api/issues/{issue_id}", response_model=IssueResponse)
def update_issue(issue_id: int, payload: IssueUpdate, user: User = Depends(current_user),
                 db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    require_change(issue, user)
    return apply_update(db, issue, payload)


@app.delete("/api/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue(issue_id: int, user: User = Depends(current_user),
                 db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    require_change(issue, user)
    db.delete(issue)
    db.commit()


# ---------- Pages ----------
def login_page(request, error=None, code=200):
    return templates.TemplateResponse(request, "login.html", {"error": error}, status_code=code)


@app.get("/login", response_class=HTMLResponse)
def ui_login_page(request: Request):
    return login_page(request)


@app.post("/login")
def ui_login(request: Request, username: str = Form(...), password: str = Form(...),
             action: str = Form("login"), db: Session = Depends(get_db)):
    if action == "register":
        try:
            user = create_user(db, Credentials(username=username, password=password))
        except ValidationError:
            return login_page(request, "Username: 3+ letters or digits. Password: 8+ characters.", 422)
        except HTTPException as exc:
            return login_page(request, exc.detail, exc.status_code)
    else:
        user = db.query(User).filter(User.username == username.lower()).first()
        if user is None or not verify_password(password, user.password_hash):
            return login_page(request, "Wrong username or password.", 401)
    return signed_in(request, user, RedirectResponse("/", status_code=303))


@app.post("/logout")
def ui_logout():
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie(COOKIE)
    return response


@app.get("/", response_class=HTMLResponse)
def ui_index(request: Request, q: str = "", status: str = "", priority: str = "",
             msg: str = "", user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = db.query(Issue)
    if q:
        query = query.filter(Issue.title.ilike(f"%{q.strip()}%"))
    if status:
        query = query.filter(Issue.status == status)
    if priority:
        query = query.filter(Issue.priority == priority)
    return templates.TemplateResponse(request, "index.html", {
        "issues": query.order_by(Issue.id.desc()).all(), "q": q, "status": status,
        "priority": priority, "message": msg})


@app.get("/issues/new", response_class=HTMLResponse)
def ui_new_issue(request: Request, user: User = Depends(current_user)):
    return templates.TemplateResponse(request, "issue_form.html", {})


@app.post("/issues/new")
def ui_create_issue(request: Request, title: str = Form(...), priority: str = Form("medium"),
                    status: str = Form("open"), user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    try:
        issue = save_new_issue(db, IssueCreate(title=title, priority=priority, status=status), user)
    except (ValidationError, HTTPException):
        return templates.TemplateResponse(request, "issue_form.html",
                                          {"error": "Check the title and values."}, status_code=422)
    return RedirectResponse(f"/issues/{issue.id}?msg=Issue+created", status_code=303)


@app.get("/issues/{issue_id}", response_class=HTMLResponse)
def ui_issue_detail(request: Request, issue_id: int, msg: str = "",
                    user: User = Depends(current_user), db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    open_issues = db.query(Issue).filter(Issue.status != "closed").all()
    return templates.TemplateResponse(request, "issue_detail.html", {
        "issue": issue, "message": msg, "categories": CATEGORIES,
        "duplicates": ai.duplicates(issue, open_issues)})


@app.post("/issues/{issue_id}/update")
def ui_update_issue(issue_id: int, title: str = Form(...), priority: str = Form(...),
                    status: str = Form(...), user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    require_change(issue, user)
    try:
        data = IssueUpdate(title=title, priority=priority, status=status)
    except ValidationError:
        raise HTTPException(status_code=422, detail="Invalid values")
    apply_update(db, issue, data)
    return RedirectResponse(f"/issues/{issue_id}?msg=Issue+updated", status_code=303)


@app.post("/issues/{issue_id}/category")
def ui_confirm_category(issue_id: int, category: str = Form(...),
                        user: User = Depends(current_user), db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    require_change(issue, user)
    if category not in CATEGORIES:
        raise HTTPException(status_code=422, detail="Unknown category")
    issue.category, issue.category_confirmed = category, True
    db.commit()
    return RedirectResponse(f"/issues/{issue_id}?msg=Category+confirmed", status_code=303)


@app.post("/issues/{issue_id}/delete")
def ui_delete_issue(issue_id: int, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    require_change(issue, user)
    db.delete(issue)
    db.commit()
    return RedirectResponse("/?msg=Issue+deleted", status_code=303)
