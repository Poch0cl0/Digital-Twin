"""Async database setup."""

from collections.abc import AsyncGenerator
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    pass


engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_db(database: AsyncEngine = engine) -> None:
    directory = Path(__file__).resolve().parents[2]
    migration = Config(str(directory / "alembic.ini"))
    migration.set_main_option("script_location", str(directory / "alembic"))

    def upgrade(connection):
        migration.attributes["connection"] = connection
        command.upgrade(migration, "head")

    async with database.begin() as conn:
        await conn.execute(text("SELECT pg_advisory_xact_lock(184106)"))
        await conn.run_sync(upgrade)
