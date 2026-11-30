from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User
from app.schemas.lesson import LessonCreate, LessonRead, LessonUpdate
from app.services.lesson_service import LessonService

router = APIRouter(prefix="/api/lessons", tags=["lessons"])

CurrentUserDep = Annotated[User, Depends(get_current_user)]
TeacherOrAdminDep = Annotated[User, Depends(require_role("teacher", "admin"))]


@router.get("", response_model=list[LessonRead])
def list_lessons(
    _: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> list[LessonRead]:
    return LessonService(db).list_lessons(skip=skip, limit=limit)


@router.post("", response_model=LessonRead, status_code=status.HTTP_201_CREATED)
def create_lesson(
    payload: LessonCreate,
    current_user: TeacherOrAdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> LessonRead:
    return LessonService(db).create_lesson(payload, current_user)


@router.get("/{lesson_id}", response_model=LessonRead)
def get_lesson(
    lesson_id: int,
    _: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
) -> LessonRead:
    return LessonService(db).get_lesson(lesson_id)


@router.patch("/{lesson_id}", response_model=LessonRead)
def update_lesson(
    lesson_id: int,
    payload: LessonUpdate,
    current_user: TeacherOrAdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> LessonRead:
    return LessonService(db).update_lesson(lesson_id, payload, current_user)


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lesson(
    lesson_id: int,
    current_user: TeacherOrAdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    LessonService(db).delete_lesson(lesson_id, current_user)
