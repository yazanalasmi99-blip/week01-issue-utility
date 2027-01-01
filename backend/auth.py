import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import Argon2Error
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import User

# Without SECRET_KEY a random one is used, so logins end on restart.
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").lower()
COOKIE = "session"
hasher = PasswordHasher()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return hasher.verify(hashed, password)
    except Argon2Error:
        return False


def make_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=8)
    return jwt.encode({"sub": str(user_id), "exp": expires}, SECRET_KEY, algorithm="HS256")


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    try:
        data = jwt.decode(request.cookies.get(COOKIE, ""), SECRET_KEY, algorithms=["HS256"])
        user = db.get(User, int(data["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if user is None:
        raise HTTPException(status_code=401, detail="Login required")
    return user


def require_change(issue, user) -> None:
    """Only the reporter, the assignee or an admin may change an issue."""
    if user.role != "admin" and user.id not in (issue.reporter_id, issue.assignee_id):
        raise HTTPException(status_code=403, detail="Not allowed to change this issue")
