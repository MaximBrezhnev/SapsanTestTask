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
    async def update_status(
        cls,
        obj_id: uuid.UUID,
        status: StatusEnum,
        db_session: AsyncSession,
    ) -> None:
        """"""

        stmt = update(cls.model).filter_by(id=obj_id).values(status=status)
        await db_session.execute(stmt)


class DocumentDAO(BaseDAO):
    pass


class QuestionDAO(BaseDAO):
    pass
