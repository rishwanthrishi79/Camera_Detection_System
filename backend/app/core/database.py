import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

logger = logging.getLogger("smartcity.database")

# Base Declarative Class
Base = declarative_base()

# Initial database URL decision
initial_db_url = settings.DATABASE_URL

def create_engine_and_factory(url: str):
    kwargs = {"echo": False}
    engine = create_async_engine(url, **kwargs)
    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    return engine, session_factory

async_engine, AsyncSessionLocal = create_engine_and_factory(initial_db_url)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for providing async database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()


async def init_db_tables():
    """Create database tables if they do not exist."""
    try:
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info(f"Database tables initialized successfully using {async_engine.url.drivername}.")
    except Exception as e:
        logger.error("Unable to initialize PostgreSQL database. Ensure PostgreSQL is running and DATABASE_URL is correct.")
        raise e
