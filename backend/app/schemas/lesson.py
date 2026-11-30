from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LessonCreate(BaseModel):
    """Жаңа сабақ жасауға арналған кіріс схемасы."""

    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class LessonUpdate(BaseModel):
    """Сабақты ішінара жаңартуға арналған схема."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = Field(default=None, min_length=1)


class LessonRead(BaseModel):
    """Сабақ деректерін қайтаруға арналған шығыс схемасы."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    content: str
    created_at: datetime
