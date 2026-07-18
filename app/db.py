from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings

engine = create_async_engine(settings.database_url, pool_size=10, max_overflow=20)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


# New columns on pre-existing tables (no migrations framework — hackathon mode).
# ADD COLUMN IF NOT EXISTS is a no-op on fresh DBs where create_all already made them.
SCHEMA_ALTERS = [
    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS product_key VARCHAR(40)",
    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS price_pence INTEGER",
    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_link TEXT",
    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS stripe_session_id VARCHAR(120)",
    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS paid_at TIMESTAMPTZ",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS sex VARCHAR(1)",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS dob DATE",
]


async def create_all() -> None:
    from sqlalchemy import text

    from app.models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for stmt in SCHEMA_ALTERS:
            await conn.execute(text(stmt))
