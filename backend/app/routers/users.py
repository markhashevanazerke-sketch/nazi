from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.user import UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["users"])

AdminDep = Annotated[User, Depends(require_role("admin"))]


@router.get("", response_model=list[UserRead])
def list_users(
    _: AdminDep,
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> list[UserRead]:
    return UserService(db).list_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    _: AdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> UserRead:
    return UserService(db).get_user(user_id)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    actor: AdminDep,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    UserService(db).delete_user(user_id, actor)
