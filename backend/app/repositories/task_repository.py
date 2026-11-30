from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task


class TaskRepository:
    """Тапсырмалар кестесімен (tasks) жұмыс істейтін SQLAlchemy репозиторийі."""

    def list(
        self,
        db: Session,
        *,
        lesson_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Task]:
        stmt = select(Task)
        if lesson_id is not None:
            stmt = stmt.where(Task.lesson_id == lesson_id)
        stmt = stmt.order_by(Task.id).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())

    def get(self, db: Session, task_id: int) -> Task | None:
        return db.get(Task, task_id)

    def create(self, db: Session, task: Task) -> Task:
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    def save(self, db: Session, task: Task) -> Task:
        db.commit()
        db.refresh(task)
        return task

    def delete(self, db: Session, task: Task) -> None:
        db.delete(task)
        db.commit()
