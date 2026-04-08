import os
from urllib.parse import parse_qs, urlparse

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL 환경변수가 설정되지 않았습니다.")


def _asyncpg_connect_args(dsn: str) -> dict:
    """연결 대기 무한정 방지 + Railway 등에서 흔한 sslmode=require 대응."""
    args: dict = {"timeout": 20}
    try:
        mode = (parse_qs(urlparse(dsn).query).get("sslmode") or [""])[0].lower()
    except Exception:
        mode = ""
    if mode in ("require", "verify-ca", "verify-full"):
        args["ssl"] = True
    elif os.getenv("DATABASE_SSL_REQUIRE", "").lower() in ("1", "true", "yes"):
        args["ssl"] = True
    return args


# libpq postgres:// 와 postgresql:// 모두 지원 → SQLAlchemy asyncpg 드라이버 URL
_sync_url = DATABASE_URL
if _sync_url.startswith("postgres://"):
    _sync_url = "postgresql://" + _sync_url[len("postgres://") :]
ASYNC_DATABASE_URL = _sync_url.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(
    ASYNC_DATABASE_URL,
    connect_args=_asyncpg_connect_args(DATABASE_URL),
    pool_pre_ping=True,
)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as db:
        yield db
