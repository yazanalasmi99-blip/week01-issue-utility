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


@app.post("/issues", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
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


@app.get("/issues", response_model=List[IssueResponse])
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


@app.get("/issues/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


@app.patch("/issues/{issue_id}", response_model=IssueResponse)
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


@app.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    db.delete(issue)
    db.commit()
    return None
