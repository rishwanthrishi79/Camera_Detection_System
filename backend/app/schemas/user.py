from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr


class RoleSchema(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    permissions: List[str]

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role_name: str = "SECURITY_OPERATOR"


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: RoleSchema
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
