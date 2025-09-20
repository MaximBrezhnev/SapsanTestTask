import uuid
from typing import Type, TypeVar

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.base import Base
from src.db.models import DocumentModel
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
    pass


class QuestionDAO(BaseDAO):
    pass
