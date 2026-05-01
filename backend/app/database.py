import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# ─── Config ───────────────────────────────────────────────────────────────────
# Switch to PostgreSQL by setting DATABASE_URL env var:
# postgresql+asyncpg://user:pass@localhost/wealthterm
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./wealthterm.db"
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    # For SQLite: avoid "same thread" issue
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def init_db():
    from app import models  # noqa: F401 — ensures models are registered
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
