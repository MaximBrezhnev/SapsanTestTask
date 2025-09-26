from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.src_config import src_settings


class Base(DeclarativeBase):
    pass


EngineLocal = create_async_engine(
    url=src_settings.DATABASE_URL,
)
SessionLocal = async_sessionmaker(
    bind=EngineLocal,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    class_=AsyncSession,
)
