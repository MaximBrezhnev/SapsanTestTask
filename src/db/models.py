import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.schemas import StatusEnum


class DocumentModel(Base):
    """Модель загруженного документа."""

    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
    )
    indexing_status: Mapped[str] = mapped_column(
        comment="Статус файла с точки зрения прохождения индексации.",
        default=StatusEnum.in_progress,
    )



class QuestionModel(Base):
    """Модель вопроса по документу."""

    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )
    question_text: Mapped[str] = mapped_column(
        comment="Текст вопроса по документу."
    )
    answer_text: Mapped[str] = mapped_column(
        nullable=True,
        comment="Текст ответа на вопрос по документу."
    )
    status: Mapped[str] = mapped_column(
        comment="Текущий статус обработки вопроса.",
        default=StatusEnum.in_progress,
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(column="documents.id", ondelete="CASCADE"),
        comment="ID документа, по которому задан вопрос.",
    )