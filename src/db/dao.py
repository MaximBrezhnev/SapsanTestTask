import uuid
from typing import Type, TypeVar

from sqlalchemy import update, RowMapping, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.base import Base
from src.db.models import DocumentModel, QuestionModel
from src.schemas import StatusEnum

ModelType = TypeVar("ModelType", bound=Base)

class BaseDAO:
    model: Type[ModelType]

    @classmethod
    async def update(
        cls,
        obj_id: uuid.UUID,
        db_session: AsyncSession,
        values: dict,
    ) -> None:
        """"""

        stmt = update(cls.model).filter_by(id=obj_id).values(**values)
        await db_session.execute(stmt)


class DocumentDAO(BaseDAO):
    model = DocumentModel


class QuestionDAO(BaseDAO):
    model = QuestionModel

    @classmethod
    async def get_by_id(
        cls, question_id: uuid.UUID, db_session: AsyncSession,
    ) -> RowMapping:
        stmt = select(
            cls.model.question_text,
            cls.model.answer_text,
            cls.model.status
        ).filter_by(id=question_id)
        result = await db_session.execute(stmt)
        return result.mappings().one_or_none()