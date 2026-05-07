from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..core.security import get_current_user
from ..models.user import User, UserRole
from ..models.project import Project, ProjectMember, MemberRole
from ..schemas.project import ProjectCreate, ProjectUpdate, ProjectOut, AddMemberRequest, UpdateMemberRole

router = APIRouter(prefix="/api/projects", tags=["Projects"])

def get_project_or_404(project_id: int, db: Session) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

def get_member_role(project: Project, user_id: int):
    for m in project.members:
        if m.user_id == user_id:
            return m.role
    return None

def require_project_access(project: Project, user: User):
    if user.role == UserRole.admin:
        return
    if project.owner_id == user.id:
        return
    member_role = get_member_role(project, user.id)
    if not member_role:
        raise HTTPException(status_code=403, detail="Not a project member")

def require_project_admin(project: Project, user: User):
    if user.role == UserRole.admin:
        return
    if project.owner_id == user.id:
        return
    member_role = get_member_role(project, user.id)
    if member_role != MemberRole.admin:
        raise HTTPException(status_code=403, detail="Admin access required")

@router.post("/", response_model=ProjectOut, status_code=201)
def create_project(data: ProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = Project(name=data.name, description=data.description, owner_id=current_user.id)
    db.add(project)
    db.flush()

    # Owner is auto-added as admin member
    member = ProjectMember(project_id=project.id, user_id=current_user.id, role=MemberRole.admin)
    db.add(member)
    db.commit()
    db.refresh(project)

    result = ProjectOut.model_validate(project)
    result.task_count = len(project.tasks)
    return result

@router.get("/", response_model=List[ProjectOut])
def list_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == UserRole.admin:
        projects = db.query(Project).all()
    else:
        member_project_ids = [m.project_id for m in current_user.project_memberships]
        owned_ids = [p.id for p in current_user.owned_projects]
        all_ids = list(set(member_project_ids + owned_ids))
        projects = db.query(Project).filter(Project.id.in_(all_ids)).all()

    result = []
    for p in projects:
        po = ProjectOut.model_validate(p)
        po.task_count = len(p.tasks)
        result.append(po)
    return result

@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_access(project, current_user)
    result = ProjectOut.model_validate(project)
    result.task_count = len(project.tasks)
    return result

@router.put("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, data: ProjectUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_admin(project, current_user)

    if data.name is not None:
        project.name = data.name
    if data.description is not None:
        project.description = data.description
    if data.status is not None:
        project.status = data.status
    db.commit()
    db.refresh(project)
    result = ProjectOut.model_validate(project)
    result.task_count = len(project.tasks)
    return result

@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    if project.owner_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Only project owner or admin can delete")
    db.delete(project)
    db.commit()

@router.post("/{project_id}/members", status_code=201)
def add_member(project_id: int, data: AddMemberRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_admin(project, current_user)

    existing = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == data.user_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already a member")

    member = ProjectMember(project_id=project_id, user_id=data.user_id, role=data.role)
    db.add(member)
    db.commit()
    return {"message": "Member added"}

@router.delete("/{project_id}/members/{user_id}", status_code=204)
def remove_member(project_id: int, user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_admin(project, current_user)

    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user_id
    ).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    if user_id == project.owner_id:
        raise HTTPException(status_code=400, detail="Cannot remove project owner")
    db.delete(member)
    db.commit()
