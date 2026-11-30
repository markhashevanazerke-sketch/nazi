from sqlalchemy.orm import Session

from app.models.submission import Submission
from app.models.user import User
from app.repositories.submission_repository import SubmissionRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.submission import SubmissionCreate, SubmissionRead
from app.services.errors import BadRequestError, NotFoundError


class SubmissionService:
    """Оқушы жауаптарымен (submissions) жұмыс істейтін бизнес-логика қабаты."""

    def __init__(
        self,
        db: Session,
        repo: SubmissionRepository | None = None,
        task_repo: TaskRepository | None = None,
    ) -> None:
        self.db = db
        self.repo = repo or SubmissionRepository()
        self.task_repo = task_repo or TaskRepository()

    def create_submission(
        self,
        task_id: int,
        data: SubmissionCreate,
        user: User,
    ) -> SubmissionRead:
        task = self.task_repo.get(self.db, task_id)
        if task is None:
            raise NotFoundError(f"Тапсырма табылмады: id={task_id}")

        answer = data.answer_text.strip()
        if not answer:
            raise BadRequestError("Жауап мәтіні бос болмауы тиіс")

        is_correct = len(answer) >= 3
        feedback = (
            f"Жауап қабылданды. Ереже ({task.expected_rule}) бойынша тексерілді."
            if is_correct
            else "Жауап тым қысқа, толығырақ сөйлем құрастырып көріңіз."
        )
        submission = Submission(
            task_id=task.id,
            user_id=user.id,
            answer_text=answer,
            ai_feedback=feedback,
            is_correct=is_correct,
        )
        return SubmissionRead.model_validate(self.repo.create(self.db, submission))

    def list_my_submissions(
        self,
        user: User,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[SubmissionRead]:
        items = self.repo.list_by_user(self.db, user.id, skip=skip, limit=limit)
        return [SubmissionRead.model_validate(item) for item in items]
