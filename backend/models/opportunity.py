"""Opportunity model — a validated market problem discovered by the Opportunity Hunter agent."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, JSON, Float, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column
from backend.core.database import Base


class Opportunity(Base):
    __tablename__ = "opportunities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), nullable=True, index=True)

    title: Mapped[str] = mapped_column(String(500), nullable=False)
    problem_statement: Mapped[str] = mapped_column(Text, nullable=False)
    industry: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(100), nullable=False)  # google | bing | stocks

    # Scores (0-100)
    demand_score: Mapped[float] = mapped_column(Float, default=0.0)
    competition_score: Mapped[float] = mapped_column(Float, default=0.0)  # lower = less competition
    growth_score: Mapped[float] = mapped_column(Float, default=0.0)
    difficulty_score: Mapped[float] = mapped_column(Float, default=0.0)  # lower = easier
    overall_score: Mapped[float] = mapped_column(Float, default=0.0)

    estimated_market_size_usd: Mapped[float] = mapped_column(Float, nullable=True)
    customer_pain_points: Mapped[list] = mapped_column(JSON, default=list)
    market_trends: Mapped[list] = mapped_column(JSON, default=list)

    # Data provenance — all data sources used
    data_sources: Mapped[list] = mapped_column(JSON, default=list)
    validated: Mapped[bool] = mapped_column(default=False)
    validation_notes: Mapped[str] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    saved: Mapped[bool] = mapped_column(default=False)
