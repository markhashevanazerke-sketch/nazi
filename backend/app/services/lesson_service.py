from sqlalchemy.orm import Session

from app.models.lesson import Lesson
from app.models.user import User
from app.repositories.lesson_repository import LessonRepository
from app.schemas.lesson import LessonCreate, LessonRead, LessonUpdate
from app.services.errors import ForbiddenError, NotFoundError


class LessonService:
    """Сабақтармен (lessons) жұмыс істейтін бизнес-логика қабаты."""

    def __init__(self, db: Session, repo: LessonRepository | None = None) -> None:
        self.db = db
        self.repo = repo or LessonRepository()

    def _get(self, lesson_id: int) -> Lesson:
        lesson = self.repo.get(self.db, lesson_id)
        if lesson is None:
            raise NotFoundError(f"Сабақ табылмады: id={lesson_id}")
        return lesson

    def _get_own(self, lesson_id: int, user: User) -> Lesson:
        lesson = self._get(lesson_id)
        if lesson.user_id != user.id and user.role != "admin":
            raise ForbiddenError("Бұл сабақ сіздікі емес")
        return lesson

    def list_lessons(self, *, skip: int = 0, limit: int = 100) -> list[LessonRead]:
        lessons = self.repo.list(self.db, skip=skip, limit=limit)
        return [LessonRead.model_validate(item) for item in lessons]

    def get_lesson(self, lesson_id: int) -> LessonRead:
        return LessonRead.model_validate(self._get(lesson_id))

    def create_lesson(self, data: LessonCreate, user: User) -> LessonRead:
        lesson = Lesson(
            user_id=user.id,
            title=data.title,
            content=data.content,
        )
        created = self.repo.create(self.db, lesson)
        return LessonRead.model_validate(created)

    def update_lesson(
        self,
        lesson_id: int,
        data: LessonUpdate,
        user: User,
    ) -> LessonRead:
        lesson = self._get_own(lesson_id, user)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in changes.items():
            setattr(lesson, field, value)
        saved = self.repo.save(self.db, lesson)
        return LessonRead.model_validate(saved)

    def delete_lesson(self, lesson_id: int, user: User) -> None:
        lesson = self._get_own(lesson_id, user)
        self.repo.delete(self.db, lesson)
