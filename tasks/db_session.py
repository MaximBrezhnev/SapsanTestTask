from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.base import SessionLocal


@asynccontextmanager
async def tasks_db_session() -> AsyncGenerator[AsyncSession, None]:
    """"
    """

    async with SessionLocal() as session:
        try:
            yield session
        except Exception as ex:
            await session.rollback()
            raise ex
