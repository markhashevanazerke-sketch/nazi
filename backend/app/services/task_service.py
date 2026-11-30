from sqlalchemy.orm import Session

from app.models.lesson import Lesson
from app.models.task import Task
from app.models.user import User
from app.repositories.lesson_repository import LessonRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.errors import BadRequestError, ForbiddenError, NotFoundError


class TaskService:
    """Тапсырмалармен (tasks) жұмыс істейтін бизнес-логика қабаты."""

    def __init__(
        self,
        db: Session,
        repo: TaskRepository | None = None,
        lesson_repo: LessonRepository | None = None,
    ) -> None:
        self.db = db
        self.repo = repo or TaskRepository()
        self.lesson_repo = lesson_repo or LessonRepository()

    def _get_lesson_own(self, lesson_id: int, user: User) -> Lesson:
        lesson = self.lesson_repo.get(self.db, lesson_id)
        if lesson is None:
            raise NotFoundError(f"Сабақ табылмады: id={lesson_id}")
        if lesson.user_id != user.id and user.role != "admin":
            raise ForbiddenError("Бұл сабақ сіздікі емес")
        return lesson

    def _get_own(self, task_id: int, user: User) -> Task:
        task = self.repo.get(self.db, task_id)
        if task is None:
            raise NotFoundError(f"Тапсырма табылмады: id={task_id}")
        self._get_lesson_own(task.lesson_id, user)
        return task

    def create_task(self, lesson_id: int, data: TaskCreate, user: User) -> TaskRead:
        self._get_lesson_own(lesson_id, user)
        if data.prompt_text.strip() == data.expected_rule.strip():
            raise BadRequestError("Тапсырма мәтіні мен ереже бірдей болмауы тиіс")
        task = Task(
            lesson_id=lesson_id,
            prompt_text=data.prompt_text,
            expected_rule=data.expected_rule,
        )
        return TaskRead.model_validate(self.repo.create(self.db, task))

    def update_task(self, task_id: int, data: TaskUpdate, user: User) -> TaskRead:
        task = self._get_own(task_id, user)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in changes.items():
            setattr(task, field, value)
        if task.prompt_text.strip() == task.expected_rule.strip():
            raise BadRequestError("Тапсырма мәтіні мен ереже бірдей болмауы тиіс")
        return TaskRead.model_validate(self.repo.save(self.db, task))

    def delete_task(self, task_id: int, user: User) -> None:
        task = self._get_own(task_id, user)
        self.repo.delete(self.db, task)
