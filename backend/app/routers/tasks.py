from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/api", tags=["tasks"])

TeacherOrAdminDep = Annotated[User, Depends(require_role("teacher", "admin"))]


@router.post(
    "/lessons/{lesson_id}/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    lesson_id: int,
    payload: TaskCreate,
    current_user: TeacherOrAdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> TaskRead:
    return TaskService(db).create_task(lesson_id, payload, current_user)


@router.patch("/tasks/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: TeacherOrAdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> TaskRead:
    return TaskService(db).update_task(task_id, payload, current_user)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: TeacherOrAdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    TaskService(db).delete_task(task_id, current_user)
