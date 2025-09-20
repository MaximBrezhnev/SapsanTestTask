import uuid
from enum import Enum

from pydantic import BaseModel, Field


# MARK: Enum
class StatusEnum(str, Enum):
    """Класс для выбора статуса индексации документа / ответа на вопрос по документу."""

    in_progress = "in_progress"
    completed = "completed"
    error = "error"


# MARK: Pydantic
class UploadedDocumentReadSchema(BaseModel):
    """Схема получения загруженного документа."""

    id: uuid.UUID = Field(description="`id` загруженного документа.")


class QuestionCreateSchema(BaseModel):
    """Схема создания вопроса по документу."""

    question_text: str = Field(description="Текст вопроса по документу.")


class AskedQuestionReadSchema(BaseModel):
    """Схема отображения данных вопроса после его отправки."""

    id:  uuid.UUID = Field(description="`id` заданного вопроса.")


class QuestionReadSchema(BaseModel):
    """Схема отображения данных вопроса по документу."""

    question_text: str = Field(
        description="Текст вопроса по документу."
    )
    answer_text: str | None = Field(
        description="Текст ответа, если он уже был сформирован."
    )
    status: StatusEnum = Field(
        description=StatusEnum.__doc__,
    )