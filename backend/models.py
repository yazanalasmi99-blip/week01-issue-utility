from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from backend.db import Base


class User(Base):
    __tablename__ = "di_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(40), nullable=False, default="reporter")

    reported_issues = relationship(
        "Issue",
        back_populates="reporter",
        foreign_keys="Issue.reporter_id",
    )


class Issue(Base):
    __tablename__ = "di_issues"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    priority = Column(String(20), nullable=False, default="medium")
    status = Column(String(20), nullable=False, default="open")
    reporter_id = Column(Integer, ForeignKey("di_users.id"), nullable=True)
    assignee_id = Column(Integer, ForeignKey("di_users.id"), nullable=True)
    category = Column(String(40), nullable=True)
    confidence = Column(Float, nullable=True)
    category_confirmed = Column(Boolean, nullable=False, default=False)
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    reporter = relationship(
        "User",
        back_populates="reported_issues",
        foreign_keys=[reporter_id],
    )
    events = relationship(
        "IssueEvent",
        back_populates="issue",
        cascade="all, delete-orphan",
    )


class IssueEvent(Base):
    __tablename__ = "di_issue_events"

    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(
        Integer,
        ForeignKey("di_issues.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    action = Column(String(120), nullable=False)
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    issue = relationship("Issue", back_populates="events")
