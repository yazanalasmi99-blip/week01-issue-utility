from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

PriorityType = Literal["low", "medium", "high"]
StatusType = Literal["open", "in_progress", "closed"]


class IssueCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    priority: PriorityType = "medium"
    status: StatusType = "open"
    assignee_id: Optional[int] = Field(default=None, gt=0)


class IssueUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    priority: Optional[PriorityType] = None
    status: Optional[StatusType] = None


class IssueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    priority: str
    status: str
    reporter_id: Optional[int]
    assignee_id: Optional[int]
    category: Optional[str]
    confidence: Optional[float]
    category_confirmed: bool
    created_at: datetime


class Credentials(BaseModel):
    username: str = Field(..., min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(..., min_length=8, max_length=128)
