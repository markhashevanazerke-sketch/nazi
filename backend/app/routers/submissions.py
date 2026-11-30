from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.submission import SubmissionCreate, SubmissionRead
from app.services.submission_service import SubmissionService

router = APIRouter(prefix="/api", tags=["submissions"])

StudentDep = Annotated[User, Depends(require_role("student"))]


@router.post(
    "/tasks/{task_id}/submissions",
    response_model=SubmissionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_submission(
    task_id: int,
    payload: SubmissionCreate,
    current_user: StudentDep,
    db: Annotated[Session, Depends(get_db)],
) -> SubmissionRead:
    return SubmissionService(db).create_submission(task_id, payload, current_user)


@router.get("/submissions/me", response_model=list[SubmissionRead])
def list_my_submissions(
    current_user: StudentDep,
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> list[SubmissionRead]:
    return SubmissionService(db).list_my_submissions(
        current_user,
        skip=skip,
        limit=limit,
    )
