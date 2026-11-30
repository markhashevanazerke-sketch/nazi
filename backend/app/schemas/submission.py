from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SubmissionCreate(BaseModel):
    """Тапсырмаға жауап жіберуге арналған кіріс схемасы."""

    answer_text: str = Field(min_length=1)


class SubmissionRead(BaseModel):
    """Жіберілген жауапты қайтаруға арналған шығыс схемасы."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    user_id: int
    answer_text: str
    ai_feedback: str | None
    is_correct: bool
    created_at: datetime
