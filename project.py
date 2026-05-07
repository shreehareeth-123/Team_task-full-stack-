from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from ..models.project import ProjectStatus, MemberRole
from .user import UserOut

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ProjectStatus] = None

class MemberOut(BaseModel):
    id: int
    user: UserOut
    role: MemberRole
    joined_at: datetime

    class Config:
        from_attributes = True

class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    status: ProjectStatus
    owner_id: int
    owner: UserOut
    created_at: datetime
    members: List[MemberOut] = []
    task_count: Optional[int] = 0

    class Config:
        from_attributes = True

class AddMemberRequest(BaseModel):
    user_id: int
    role: MemberRole = MemberRole.member

class UpdateMemberRole(BaseModel):
    role: MemberRole
