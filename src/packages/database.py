from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from typing import AsyncGenerator
import os
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger()

# Async database URL
# Note: Use asyncpg for PostgreSQL, aiomysql for MySQL, aiosqlite for SQLite
# PostgreSQL: postgresql+asyncpg://user:password@localhost/dbname
# MySQL: mysql+aiomysql://user:password@localhost/dbname
# SQLite: sqlite+aiosqlite:///./database.db

DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql+asyncpg://postgres:password@localhost:5432/fastapi_demo_db'
)

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    future=True
)

# Create async session factory
SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# Dependency to get async database session
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Async database session dependency for FastAPI.

    Usage:
        @app.get("/items/")
        async def read_items(db: AsyncSession = Depends(get_async_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Function to create all tables
async def create_tables():
    """Create all tables asynchronously"""
    from src.packages.models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info('✅ All tables created successfully!')


# Function to drop all tables
async def drop_tables():
    """Drop all tables asynchronously"""
    from src.packages.models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    logger.info('⚠️ All tables dropped!')


# Test database connection
async def test_connection():
    """Test async database connection"""
    try:
        async with SessionLocal() as session:
            await session.execute('SELECT 1')
        logger.info('✅ Async database connection successful!')
        return True
    except Exception as e:
        logger.info(f'❌ Async database connection failed: {str(e)}')
        return False