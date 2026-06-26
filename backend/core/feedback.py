"""Feedback system — collects, stores, and applies user feedback to improve agent behaviour."""
from datetime import datetime, timezone
from pydantic import BaseModel
from .logger import app_logger


class FeedbackEntry(BaseModel):
    action_id: str
    agent_name: str
    startup_id: str | None = None
    user_id: str
    rating: int  # 1-5
    comment: str | None = None
    correction: str | None = None  # user's correction of agent output
    timestamp: str = ""

    def model_post_init(self, __context):
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


class FeedbackStore:
    """In-memory feedback store (backed by DB in production)."""

    def __init__(self):
        self._entries: list[FeedbackEntry] = []
        self._agent_ratings: dict[str, list[int]] = {}

    def record(self, entry: FeedbackEntry):
        self._entries.append(entry)
        self._agent_ratings.setdefault(entry.agent_name, []).append(entry.rating)
        app_logger.info(
            f"FEEDBACK | agent={entry.agent_name} rating={entry.rating} "
            f"action={entry.action_id} user={entry.user_id}"
        )

    def agent_average_rating(self, agent_name: str) -> float:
        ratings = self._agent_ratings.get(agent_name, [])
        return round(sum(ratings) / len(ratings), 2) if ratings else 0.0

    def recent_corrections(self, agent_name: str, limit: int = 10) -> list[str]:
        return [
            e.correction
            for e in reversed(self._entries)
            if e.agent_name == agent_name and e.correction
        ][:limit]

    def all_entries(self) -> list[FeedbackEntry]:
        return list(reversed(self._entries))

    def summary(self) -> dict:
        return {
            agent: {
                "average_rating": self.agent_average_rating(agent),
                "total_feedback": len(ratings),
            }
            for agent, ratings in self._agent_ratings.items()
        }


# Singleton shared across the app
feedback_store = FeedbackStore()
