from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, get_password_hash
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserResponse, Token, UserCreate
from app.api.deps import get_current_user, RoleChecker
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=Token)
async def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """Authenticate user with email (username field) and password."""
    user_repo = UserRepository(db)
    user = await user_repo.get_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is deactivated"
        )

    access_token = create_access_token(subject=user.id, role=user.role.name)
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_logged_in_user_profile(
    current_user: User = Depends(get_current_user)
):
    """Retrieve current logged in user details."""
    return UserResponse.model_validate(current_user)


@router.post("/register", response_model=UserResponse, dependencies=[Depends(RoleChecker(["SUPER_ADMIN", "ADMIN"]))])
async def register_new_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new operator or analyst user (Admin only)."""
    user_repo = UserRepository(db)
    existing_user = await user_repo.get_by_email(user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists."
        )
    
    role = await user_repo.get_role_by_name(user_in.role_name)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Role '{user_in.role_name}' does not exist."
        )

    pw_hash = get_password_hash(user_in.password)
    new_user = await user_repo.create_user(
        email=user_in.email,
        password_hash=pw_hash,
        full_name=user_in.full_name,
        role_id=role.id
    )
    return UserResponse.model_validate(new_user)
