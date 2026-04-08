import os

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL 환경변수가 설정되지 않았습니다.")

# libpq postgres:// 와 postgresql:// 모두 지원 → SQLAlchemy asyncpg 드라이버 URL
_sync_url = DATABASE_URL
if _sync_url.startswith("postgres://"):
    _sync_url = "postgresql://" + _sync_url[len("postgres://") :]
ASYNC_DATABASE_URL = _sync_url.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(ASYNC_DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as db:
        yield db
