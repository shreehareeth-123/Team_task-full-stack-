from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional
from ..models.task import TaskStatus, TaskPriority
from .user import UserOut

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.medium
    due_date: Optional[date] = None
    assignee_id: Optional[int] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[date] = None
    assignee_id: Optional[int] = None

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[date]
    project_id: int
    assignee: Optional[UserOut]
    creator: UserOut
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
