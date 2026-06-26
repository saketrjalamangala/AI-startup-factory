"""User model — stores profile, preferences, learned context, and subscription plan."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, JSON, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from backend.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=True)
    plan: Mapped[str] = mapped_column(String(20), default="free")  # free | pro | enterprise
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    # AI learns this about the user over time
    learned_profile: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "industries_of_interest": [],
            "risk_appetite": "medium",
            "preferred_business_models": [],
            "past_startups": [],
            "feedback_patterns": {},
            "agent_preferences": {},
            "interaction_history": [],
        },
    )

    preferences: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "notifications": True,
            "auto_run_agents": False,
            "currency": "USD",
            "timezone": "UTC",
        },
    )

    def update_learned_profile(self, key: str, value):
        profile = self.learned_profile or {}
        profile[key] = value
        self.learned_profile = profile
