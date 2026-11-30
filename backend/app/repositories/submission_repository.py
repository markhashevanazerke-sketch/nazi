from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.submission import Submission


class SubmissionRepository:
    """Жауаптар кестесімен (submissions) жұмыс істейтін SQLAlchemy репозиторийі."""

    def list(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Submission]:
        stmt = select(Submission).order_by(Submission.id).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())

    def list_by_user(
        self,
        db: Session,
        user_id: int,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Submission]:
        stmt = (
            select(Submission)
            .where(Submission.user_id == user_id)
            .order_by(Submission.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    def get(self, db: Session, submission_id: int) -> Submission | None:
        return db.get(Submission, submission_id)

    def create(self, db: Session, submission: Submission) -> Submission:
        db.add(submission)
        db.commit()
        db.refresh(submission)
        return submission

    def save(self, db: Session, submission: Submission) -> Submission:
        db.commit()
        db.refresh(submission)
        return submission

    def delete(self, db: Session, submission: Submission) -> None:
        db.delete(submission)
        db.commit()
