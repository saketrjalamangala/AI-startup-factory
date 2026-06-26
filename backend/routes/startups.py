"""Startup workspace routes — full lifecycle management."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, field_validator
from backend.core.database import get_db
from backend.core.security import get_current_user, sanitize_input
from backend.agents.orchestrator import orchestrator
from backend.models.startup import Startup
from backend.models.opportunity import Opportunity

ALLOWED_AGENTS = {
    "opportunity_hunter", "market_analyst", "startup_generator", "business_architect",
    "product_designer", "branding_agent", "marketing_agent", "financial_agent",
    "legal_agent", "investor_readiness_agent", "execution_coach", "growth_agent",
    "customer_interview_agent", "survey_agent", "landing_page_test_agent",
    "pricing_experiment_agent", "prototype_feedback_agent", "debate_agent",
    "validation_agent",
}


def _serialize_startup(startup: Startup) -> dict:
    """Safe serialization — never expose SQLAlchemy internal state."""
    return {
        "id": startup.id,
        "user_id": startup.user_id,
        "name": startup.name,
        "tagline": startup.tagline,
        "vision": startup.vision,
        "mission": startup.mission,
        "industry": startup.industry,
        "stage": startup.stage,
        "investor_readiness_score": startup.investor_readiness_score,
        "build_progress": startup.build_progress,
        "market_analysis": startup.market_analysis,
        "business_model": startup.business_model,
        "product_design": startup.product_design,
        "branding": startup.branding,
        "marketing_plan": startup.marketing_plan,
        "financial_projections": startup.financial_projections,
        "legal_guidance": startup.legal_guidance,
        "pitch_deck": startup.pitch_deck,
        "growth_metrics": startup.growth_metrics,
        "customer_personas": startup.customer_personas,
        "debate_results": startup.debate_results,
        "customer_interviews": startup.customer_interviews,
        "survey_results": startup.survey_results,
        "launch_checklist": startup.launch_checklist,
        "created_at": startup.created_at.isoformat() if startup.created_at else None,
        "updated_at": startup.updated_at.isoformat() if startup.updated_at else None,
    }

router = APIRouter(prefix="/startups", tags=["startups"])


class CreateStartupRequest(BaseModel):
    opportunity_id: str | None = None
    industry: str
    name: str | None = None

    @field_validator("industry")
    @classmethod
    def validate_industry(cls, v: str) -> str:
        allowed = {
            "health", "sports", "construction", "agriculture", "education", "ai",
            "manufacturing", "finance", "gaming", "travel", "religion", "automotive",
            "robotics", "space", "climate", "energy", "fashion", "food", "pets", "technology",
        }
        if v.lower() not in allowed:
            raise ValueError(f"Industry must be one of: {', '.join(sorted(allowed))}")
        return v.lower()


@router.post("")
async def create_startup(
    body: CreateStartupRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    startup = Startup(
        user_id=user["user_id"],
        opportunity_id=body.opportunity_id,
        industry=body.industry,
        name=body.name,
    )
    db.add(startup)
    await db.flush()
    return {"startup_id": startup.id, "industry": startup.industry}


@router.get("")
async def list_startups(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Startup).where(Startup.user_id == user["user_id"], Startup.is_active == True)
        .order_by(Startup.updated_at.desc())
    )
    startups = result.scalars().all()
    return {
        "startups": [
            {
                "id": s.id,
                "name": s.name or "Unnamed Startup",
                "tagline": s.tagline,
                "industry": s.industry,
                "stage": s.stage,
                "investor_readiness_score": s.investor_readiness_score,
                "build_progress": s.build_progress,
                "created_at": s.created_at.isoformat(),
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            }
            for s in startups
        ]
    }


@router.get("/{startup_id}")
async def get_startup(
    startup_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Startup).where(Startup.id == startup_id, Startup.user_id == user["user_id"])
    )
    startup = result.scalar_one_or_none()
    if not startup:
        raise HTTPException(404, "Startup not found")
    return _serialize_startup(startup)


class RunAgentRequest(BaseModel):
    agent_name: str
    inputs: dict = {}
    validate_output: bool = True

    @field_validator("agent_name")
    @classmethod
    def validate_agent_name(cls, v: str) -> str:
        if v not in ALLOWED_AGENTS:
            raise ValueError(f"Unknown agent: '{v}'")
        return v


@router.post("/{startup_id}/run-agent")
async def run_agent_for_startup(
    startup_id: str,
    body: RunAgentRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Run any agent in the context of a specific startup."""
    result = await db.execute(
        select(Startup).where(Startup.id == startup_id, Startup.user_id == user["user_id"])
    )
    startup = result.scalar_one_or_none()
    if not startup:
        raise HTTPException(404, "Startup not found")

    result = await orchestrator.run_agent(
        body.agent_name,
        body.inputs,
        startup_id=startup_id,
        user_id=user["user_id"],
        validate_output=body.validate_output,
    )

    # Auto-save relevant outputs back to the startup
    await _save_agent_output_to_startup(startup, body.agent_name, result, db)
    return result


@router.post("/{startup_id}/run-pipeline")
async def run_full_pipeline(
    startup_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Run the complete startup pipeline (all stages in sequence, parallel within stages)."""
    result = await db.execute(
        select(Startup).where(Startup.id == startup_id, Startup.user_id == user["user_id"])
    )
    startup = result.scalar_one_or_none()
    if not startup:
        raise HTTPException(404, "Startup not found")

    pipeline_result = await orchestrator.run_full_startup_pipeline(
        industry=startup.industry,
        startup_id=startup_id,
        user_id=user["user_id"],
    )

    # Update startup with all outputs
    startup.market_analysis = pipeline_result.get("market_analysis", {})
    startup.business_model = pipeline_result.get("business_model", {})
    startup.product_design = pipeline_result.get("product", {})
    startup.branding = pipeline_result.get("branding", {})
    startup.marketing_plan = pipeline_result.get("marketing", {})
    startup.legal_guidance = pipeline_result.get("legal", {})
    startup.financial_projections = pipeline_result.get("financials", {})
    startup.build_progress = {k: True for k in startup.build_progress}
    return {"pipeline_complete": True, "startup_id": startup_id, "result": pipeline_result}


@router.post("/{startup_id}/debate")
async def run_debate(
    startup_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Run AI Debate Mode — 6 roles evaluate the startup simultaneously."""
    result = await db.execute(
        select(Startup).where(Startup.id == startup_id, Startup.user_id == user["user_id"])
    )
    startup = result.scalar_one_or_none()
    if not startup:
        raise HTTPException(404, "Startup not found")

    debate_result = await orchestrator.run_agent(
        "debate_agent",
        inputs={"startup": _serialize_startup(startup)},
        startup_id=startup_id,
        user_id=user["user_id"],
    )
    startup.debate_results = startup.debate_results + [debate_result]
    return debate_result


async def _save_agent_output_to_startup(startup: Startup, agent_name: str, output: dict, db: AsyncSession):
    """Map agent outputs to startup fields."""
    field_map = {
        "market_analyst": "market_analysis",
        "business_architect": "business_model",
        "product_designer": "product_design",
        "branding_agent": "branding",
        "marketing_agent": "marketing_plan",
        "financial_agent": "financial_projections",
        "legal_agent": "legal_guidance",
        "investor_readiness_agent": "pitch_deck",
        "growth_agent": "growth_metrics",
    }
    field = field_map.get(agent_name)
    if field:
        setattr(startup, field, output)

    # Update build progress
    progress_map = {
        "opportunity_hunter": "opportunity_found",
        "market_analyst": "market_analyzed",
        "business_architect": "business_designed",
        "product_designer": "product_planned",
        "branding_agent": "brand_created",
        "marketing_agent": "marketing_ready",
        "financial_agent": "financials_modeled",
    }
    progress_key = progress_map.get(agent_name)
    if progress_key:
        bp = dict(startup.build_progress or {})
        bp[progress_key] = True
        startup.build_progress = bp

    # Update investor readiness score
    if agent_name == "investor_readiness_agent":
        startup.investor_readiness_score = output.get("readiness_score", 0)
