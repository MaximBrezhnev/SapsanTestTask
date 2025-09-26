from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.base import SessionLocal


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Открыть и вернуть асинхронную сессию SQLAlchemy при первом запуске генератора.

    Закрыть при повторном запуске.
    """

    async with SessionLocal() as session:
        yield session
