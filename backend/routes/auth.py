"""Authentication routes — register, login, token refresh."""
from datetime import timedelta
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from backend.core.database import get_db
from backend.core.security import hash_password, verify_password, create_access_token
from backend.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    plan: str


@router.post("/register", response_model=TokenResponse)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
        full_name=body.full_name,
    )
    db.add(user)
    await db.flush()

    token = create_access_token({"sub": user.id, "email": user.email, "plan": user.plan})
    return TokenResponse(access_token=token, user_id=user.id, email=user.email, plan=user.plan)


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    # Always run bcrypt to prevent user-enumeration via timing differences
    _dummy_hash = "$2b$12$KIXf2zYvH0Sg6b7NI5UNTukl3q2P9xp5lFlW2.DXQP2rNQjEFSUy"
    check_hash = user.hashed_password if user else _dummy_hash
    password_ok = verify_password(body.password, check_hash)
    if not user or not password_ok:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.id, "email": user.email, "plan": user.plan})
    return TokenResponse(access_token=token, user_id=user.id, email=user.email, plan=user.plan)
