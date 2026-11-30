from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    """Жаңа тапсырма жасауға арналған кіріс схемасы."""

    prompt_text: str = Field(min_length=1)
    expected_rule: str = Field(min_length=1)


class TaskUpdate(BaseModel):
    """Тапсырманы ішінара жаңартуға арналған схема."""

    prompt_text: str | None = Field(default=None, min_length=1)
    expected_rule: str | None = Field(default=None, min_length=1)


class TaskRead(BaseModel):
    """Тапсырма деректерін қайтаруға арналған шығыс схемасы."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    lesson_id: int
    prompt_text: str
    expected_rule: str
    created_at: datetime
