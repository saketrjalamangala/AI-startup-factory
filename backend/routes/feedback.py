"""Feedback routes â€” submit ratings and corrections after agent actions."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from backend.core.security import get_current_user
from backend.core.feedback import feedback_store, FeedbackEntry

router = APIRouter(prefix="/feedback", tags=["feedback"])


class FeedbackRequest(BaseModel):
    action_id: str
    agent_name: str
    startup_id: str | None = None
    rating: int  # 1-5
    comment: str | None = None
    correction: str | None = None


@router.post("")
async def submit_feedback(
    body: FeedbackRequest,
    user: dict = Depends(get_current_user),
):
    """Submit feedback for an agent action. Corrections are applied in future runs."""
    entry = FeedbackEntry(
        action_id=body.action_id,
        agent_name=body.agent_name,
        startup_id=body.startup_id,
        user_id=user["user_id"],
        rating=body.rating,
        comment=body.comment,
        correction=body.correction,
    )
    feedback_store.record(entry)
    return {"recorded": True, "message": "Thank you for your feedback. It will improve future results."}


@router.get("/summary")
async def get_feedback_summary(user: dict = Depends(get_current_user)):
    return {"summary": feedback_store.summary()}


@router.get("/recent")
async def get_recent_feedback(limit: int = 20, user: dict = Depends(get_current_user)):
    entries = feedback_store.all_entries()[:limit]
    return {"feedback": [e.model_dump() for e in entries]}

