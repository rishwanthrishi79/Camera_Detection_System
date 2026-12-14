from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.models.user import User, Role


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).options(selectinload(User.role)).where(User.email == email)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_id(self, user_id: str) -> Optional[User]:
        stmt = select(User).options(selectinload(User.role)).where(User.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_role_by_name(self, name: str) -> Optional[Role]:
        stmt = select(Role).where(Role.name == name)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_role(self, name: str, permissions: List[str], description: Optional[str] = None) -> Role:
        role = Role(name=name, permissions=permissions, description=description)
        self.db.add(role)
        await self.db.flush()
        return role

    async def create_user(self, email: str, password_hash: str, full_name: str, role_id: str) -> User:
        user = User(
            email=email,
            password_hash=password_hash,
            full_name=full_name,
            role_id=role_id,
            is_active=True
        )
        self.db.add(user)
        await self.db.flush()
        return await self.get_by_id(user.id)
