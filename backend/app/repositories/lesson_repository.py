from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.lesson import Lesson


class LessonRepository:
    """Сабақтар кестесімен (lessons) жұмыс істейтін SQLAlchemy репозиторийі."""

    def list(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Lesson]:
        stmt = select(Lesson).order_by(Lesson.id).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())

    def get(self, db: Session, lesson_id: int) -> Lesson | None:
        return db.get(Lesson, lesson_id)

    def create(self, db: Session, lesson: Lesson) -> Lesson:
        db.add(lesson)
        db.commit()
        db.refresh(lesson)
        return lesson

    def save(self, db: Session, lesson: Lesson) -> Lesson:
        db.commit()
        db.refresh(lesson)
        return lesson

    def delete(self, db: Session, lesson: Lesson) -> None:
        db.delete(lesson)
        db.commit()
