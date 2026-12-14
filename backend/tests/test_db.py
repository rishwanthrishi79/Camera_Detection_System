import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.database import Base
from app.models.user import Role, User
from app.core.security import get_password_hash
from sqlalchemy.future import select


@pytest.mark.asyncio
async def test_async_database_crud():
    # Use SQLite in-memory for fast unit test execution
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        role = Role(name="TEST_ROLE", description="Test Role", permissions=["read"])
        session.add(role)
        await session.commit()

        stmt = select(Role).where(Role.name == "TEST_ROLE")
        res = await session.execute(stmt)
        saved_role = res.scalars().first()
        assert saved_role is not None
        assert saved_role.name == "TEST_ROLE"

        user = User(
            email="test@smartcity.gov",
            password_hash=get_password_hash("password123"),
            full_name="Test Operator",
            role_id=saved_role.id
        )
        session.add(user)
        await session.commit()

        stmt_user = select(User).where(User.email == "test@smartcity.gov")
        user_res = await session.execute(stmt_user)
        saved_user = user_res.scalars().first()
        assert saved_user is not None
        assert saved_user.full_name == "Test Operator"
