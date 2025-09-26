import uuid
from typing import Type, TypeVar

from sqlalchemy import RowMapping, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.base import Base
from src.db.models import DocumentModel, QuestionModel
from src.schemas import StatusEnum

ModelType = TypeVar("ModelType", bound=Base)


class BaseDAO:
    """Базовый класс слоя доступа к данным."""

    model: Type[ModelType]

    @classmethod
    async def update(
        cls,
        obj_id: uuid.UUID,
        db_session: AsyncSession,
        values: dict,
    ) -> None:
        """
        Обновить запись в БД с переданным `obj_id`.
        """

        stmt = update(cls.model).filter_by(id=obj_id).values(**values)
        await db_session.execute(stmt)


class DocumentDAO(BaseDAO):
    """Слой доступа к данным модели `DocumentModel`."""

    model = DocumentModel

    @classmethod
    async def check_if_completed_doc_exists(
        cls,
        document_id: uuid.UUID,
        db_session: AsyncSession,
    ) -> bool:
        """
        Проверить, существует ли документ в БД c
        переданным `id` со статусом индексации `completed`.
        """

        stmt = (
            select(1)
            .select_from(cls.model)
            .filter_by(
                id=document_id,
                indexing_status=StatusEnum.completed,
            )
        )
        return bool(await db_session.scalar(stmt))


class QuestionDAO(BaseDAO):
    """Слой доступа к данным модели `QuestionModel`."""

    model = QuestionModel

    @classmethod
    async def get_by_id(
        cls,
        question_id: uuid.UUID,
        db_session: AsyncSession,
    ) -> RowMapping:
        """Получить данные вопроса из БД по его `id`."""

        stmt = select(
            cls.model.question_text, cls.model.answer_text, cls.model.status
        ).filter_by(id=question_id)
        result = await db_session.execute(stmt)
        return result.mappings().one_or_none()
