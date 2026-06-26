"""User profile routes — profile, learned context, preferences."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/profile")
async def get_profile(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await db.execute(select(User).where(User.id == user["user_id"]))
    u = result.scalar_one_or_none()
    if not u:
        raise HTTPException(404, "User not found")
    return {
        "id": u.id,
        "email": u.email,
        "full_name": u.full_name,
        "plan": u.plan,
        "learned_profile": u.learned_profile,
        "preferences": u.preferences,
        "created_at": u.created_at.isoformat(),
    }


class UpdateLearnedProfileRequest(BaseModel):
    industries_of_interest: list[str] | None = None
    risk_appetite: str | None = None
    preferred_business_models: list[str] | None = None


@router.patch("/learned-profile")
async def update_learned_profile(
    body: UpdateLearnedProfileRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Update the AI's learned model of the user — called automatically as user interacts."""
    result = await db.execute(select(User).where(User.id == user["user_id"]))
    u = result.scalar_one_or_none()
    if not u:
        raise HTTPException(404, "User not found")

    profile = dict(u.learned_profile or {})
    if body.industries_of_interest is not None:
        profile["industries_of_interest"] = body.industries_of_interest
    if body.risk_appetite is not None:
        profile["risk_appetite"] = body.risk_appetite
    if body.preferred_business_models is not None:
        profile["preferred_business_models"] = body.preferred_business_models

    u.learned_profile = profile
    return {"updated": True, "learned_profile": profile}
