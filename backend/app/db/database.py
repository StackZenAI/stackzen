from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# Create the async database engine
engine = create_async_engine(
    settings.database_url,
    echo=False,
)

# Create a session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.
    """
    pass


async def get_db():
    """
    FastAPI dependency that provides one
    database session per request.
    """
    async with AsyncSessionLocal() as session:
        yield session