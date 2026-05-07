from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from ..core.database import get_db
from ..core.security import get_current_user
from ..models.user import User, UserRole
from ..models.project import Project, ProjectMember, MemberRole
from ..models.task import Task, TaskStatus
from ..schemas.task import TaskCreate, TaskUpdate, TaskOut

router = APIRouter(prefix="/api/projects/{project_id}/tasks", tags=["Tasks"])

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
    if not get_member_role(project, user.id):
        raise HTTPException(status_code=403, detail="Not a project member")

def require_project_admin(project: Project, user: User):
    if user.role == UserRole.admin:
        return
    if project.owner_id == user.id:
        return
    role = get_member_role(project, user.id)
    if role != MemberRole.admin:
        raise HTTPException(status_code=403, detail="Admin access required")

@router.post("/", response_model=TaskOut, status_code=201)
def create_task(project_id: int, data: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_access(project, current_user)

    task = Task(
        title=data.title,
        description=data.description,
        priority=data.priority,
        due_date=data.due_date,
        assignee_id=data.assignee_id,
        creator_id=current_user.id,
        project_id=project_id
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@router.get("/", response_model=List[TaskOut])
def list_tasks(
    project_id: int,
    status: Optional[TaskStatus] = None,
    assignee_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = get_project_or_404(project_id, db)
    require_project_access(project, current_user)

    query = db.query(Task).filter(Task.project_id == project_id)
    if status:
        query = query.filter(Task.status == status)
    if assignee_id:
        query = query.filter(Task.assignee_id == assignee_id)
    return query.all()

@router.get("/{task_id}", response_model=TaskOut)
def get_task(project_id: int, task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_access(project, current_user)
    task = db.query(Task).filter(Task.id == task_id, Task.project_id == project_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=TaskOut)
def update_task(project_id: int, task_id: int, data: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_access(project, current_user)

    task = db.query(Task).filter(Task.id == task_id, Task.project_id == project_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(project_id: int, task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    require_project_admin(project, current_user)

    task = db.query(Task).filter(Task.id == task_id, Task.project_id == project_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


# Dashboard router (separate prefix)
dashboard_router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@dashboard_router.get("/")
def get_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = date.today()

    if current_user.role == UserRole.admin:
        all_tasks = db.query(Task).all()
        my_tasks = db.query(Task).filter(Task.assignee_id == current_user.id).all()
        projects = db.query(Project).all()
    else:
        member_ids = [m.project_id for m in current_user.project_memberships]
        projects = db.query(Project).filter(Project.id.in_(member_ids)).all()
        project_ids = [p.id for p in projects]
        all_tasks = db.query(Task).filter(Task.project_id.in_(project_ids)).all()
        my_tasks = db.query(Task).filter(Task.assignee_id == current_user.id).all()

    overdue = [t for t in all_tasks if t.due_date and t.due_date < today and t.status != TaskStatus.done]

    status_counts = {}
    for t in all_tasks:
        status_counts[t.status.value] = status_counts.get(t.status.value, 0) + 1

    return {
        "total_projects": len(projects),
        "total_tasks": len(all_tasks),
        "my_tasks": len(my_tasks),
        "overdue_tasks": len(overdue),
        "status_breakdown": status_counts,
        "recent_tasks": [TaskOut.model_validate(t) for t in sorted(all_tasks, key=lambda x: x.created_at, reverse=True)[:5]],
        "overdue_list": [TaskOut.model_validate(t) for t in overdue[:5]]
    }
