from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

# Engine — pool_pre_ping drops stale connections automatically
engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False,   # set True to log all SQL queries during debugging
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class for all SQLAlchemy models
class Base(DeclarativeBase):
    pass


# FastAPI dependency — yields a DB session per request, closes on exit
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
