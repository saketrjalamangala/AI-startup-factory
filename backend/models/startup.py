"""Startup model — the full workspace created when a user acts on an opportunity."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, JSON, Float, Text, Integer, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from backend.core.database import Base


class Startup(Base):
    __tablename__ = "startups"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    opportunity_id: Mapped[str] = mapped_column(String(36), nullable=True)

    # Identity
    name: Mapped[str] = mapped_column(String(255), nullable=True)
    tagline: Mapped[str] = mapped_column(String(500), nullable=True)
    vision: Mapped[str] = mapped_column(Text, nullable=True)
    mission: Mapped[str] = mapped_column(Text, nullable=True)
    industry: Mapped[str] = mapped_column(String(100), nullable=False)
    stage: Mapped[str] = mapped_column(String(50), default="discovery")

    # Agents outputs stored as JSON blobs
    market_analysis: Mapped[dict] = mapped_column(JSON, default=dict)
    business_model: Mapped[dict] = mapped_column(JSON, default=dict)
    product_design: Mapped[dict] = mapped_column(JSON, default=dict)
    branding: Mapped[dict] = mapped_column(JSON, default=dict)
    marketing_plan: Mapped[dict] = mapped_column(JSON, default=dict)
    financial_projections: Mapped[dict] = mapped_column(JSON, default=dict)
    legal_guidance: Mapped[dict] = mapped_column(JSON, default=dict)
    pitch_deck: Mapped[dict] = mapped_column(JSON, default=dict)
    launch_checklist: Mapped[list] = mapped_column(JSON, default=list)
    growth_metrics: Mapped[dict] = mapped_column(JSON, default=dict)

    # Validation evidence
    customer_interviews: Mapped[list] = mapped_column(JSON, default=list)
    survey_results: Mapped[dict] = mapped_column(JSON, default=dict)
    landing_page_test: Mapped[dict] = mapped_column(JSON, default=dict)
    pricing_experiments: Mapped[list] = mapped_column(JSON, default=list)
    prototype_feedback: Mapped[list] = mapped_column(JSON, default=list)

    # Customer personas
    customer_personas: Mapped[list] = mapped_column(JSON, default=list)

    # Investor readiness (0-100)
    investor_readiness_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Build progress
    build_progress: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "opportunity_found": False,
            "market_analyzed": False,
            "business_designed": False,
            "product_planned": False,
            "brand_created": False,
            "marketing_ready": False,
            "financials_modeled": False,
            "launch_ready": False,
        },
    )

    # Collaboration
    team_members: Mapped[list] = mapped_column(JSON, default=list)
    tasks: Mapped[list] = mapped_column(JSON, default=list)
    comments: Mapped[list] = mapped_column(JSON, default=list)

    # Debate mode results
    debate_results: Mapped[list] = mapped_column(JSON, default=list)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
