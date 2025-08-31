# This file handles database connection and session management.

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from .config import settings

# PostgreSQL connection string
# You can modify these values according to your PostgreSQL setup
# DATABASE_URL = settings.database_url
# PostgreSQL connection string
DATABASE_URL = f"postgresql+asyncpg://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}"

# Naming conventions for Alembic autogenerate to detect changes to constraints.
# See: https://alembic.sqlalchemy.org/en/latest/autogenerate.html#the-importance-of-naming-constraints
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
# Create SQLAlchemy engine
# Create the asynchronous SQLAlchemy engine
engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True, # Checks for "stale" connections before use
    echo=False,         # Set to True to log all SQL statements
)
# Create a configured "AsyncSession" class
AsyncSessionFactory = async_sessionmaker(
    engine,
    autoflush=False,
    expire_on_commit=False,
    class_=AsyncSession
)

# Base class for our ORM models
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=convention)

# Dependency to get a DB session for each request.
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency that provides a database session for each request.
    It ensures the session is always closed, even if errors occur.
    """
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise