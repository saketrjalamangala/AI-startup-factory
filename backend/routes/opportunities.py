"""Opportunity discovery routes."""
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.agents.orchestrator import orchestrator
from backend.models.opportunity import Opportunity
from backend.data import fetch_google_trends, fetch_sector_performance, fetch_bing_news

router = APIRouter(prefix="/opportunities", tags=["opportunities"])

INDUSTRIES = [
    "health", "sports", "construction", "agriculture", "education",
    "ai", "manufacturing", "finance", "gaming", "travel",
    "religion", "automotive", "robotics", "space", "climate",
    "energy", "fashion", "food", "pets", "technology",
]


@router.get("/industries")
async def list_industries():
    return {"industries": INDUSTRIES}


class DiscoverRequest(BaseModel):
    industry: str
    count: int = 5


@router.post("/discover")
async def discover_opportunities(
    body: DiscoverRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Run the Opportunity Hunter agent to discover new opportunities."""
    # Enrich with live data
    trends = await fetch_google_trends(body.industry)
    sector = await fetch_sector_performance(body.industry)
    news = await fetch_bing_news(f"{body.industry} market opportunity")

    result = await orchestrator.run_agent(
        "opportunity_hunter",
        inputs={
            "industry": body.industry,
            "trends_context": trends,
            "sector_performance": sector,
            "news": news,
        },
        user_id=user["user_id"],
    )

    # Persist opportunities
    opportunities_data = result.get("opportunities", [])
    saved = []
    for opp in opportunities_data:
        db_opp = Opportunity(
            user_id=user["user_id"],
            title=opp.get("title", ""),
            problem_statement=opp.get("problem_statement", ""),
            industry=body.industry,
            source="google_trends",
            demand_score=opp.get("demand_score", 0),
            competition_score=opp.get("competition_score", 0),
            growth_score=opp.get("growth_score", 0),
            difficulty_score=opp.get("difficulty_score", 0),
            overall_score=opp.get("overall_score", 0),
            estimated_market_size_usd=opp.get("estimated_market_size_usd", 0),
            customer_pain_points=opp.get("customer_pain_points", []),
            market_trends=opp.get("market_trends", []),
            data_sources=opp.get("data_sources", []),
            validated=result.get("_validation", {}).get("passed", False),
        )
        db.add(db_opp)
        saved.append(db_opp)

    await db.flush()
    return {
        "opportunities": [
            {
                "id": o.id,
                "title": o.title,
                "problem_statement": o.problem_statement,
                "overall_score": o.overall_score,
                "demand_score": o.demand_score,
                "competition_score": o.competition_score,
                "growth_score": o.growth_score,
                "difficulty_score": o.difficulty_score,
                "estimated_market_size_usd": o.estimated_market_size_usd,
                "validated": o.validated,
            }
            for o in saved
        ],
        "analysis_summary": result.get("analysis_summary", ""),
        "feedback_prompt": result.get("_feedback_prompt"),
    }


@router.get("")
async def list_opportunities(
    industry: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    query = select(Opportunity).where(Opportunity.user_id == user["user_id"])
    if industry:
        query = query.where(Opportunity.industry == industry)
    query = query.order_by(Opportunity.overall_score.desc()).limit(50)
    result = await db.execute(query)
    opps = result.scalars().all()
    return {
        "opportunities": [
            {
                "id": o.id,
                "title": o.title,
                "industry": o.industry,
                "overall_score": o.overall_score,
                "demand_score": o.demand_score,
                "competition_score": o.competition_score,
                "growth_score": o.growth_score,
                "difficulty_score": o.difficulty_score,
                "estimated_market_size_usd": o.estimated_market_size_usd,
                "validated": o.validated,
                "saved": o.saved,
                "created_at": o.created_at.isoformat(),
            }
            for o in opps
        ]
    }


@router.post("/{opportunity_id}/save")
async def save_opportunity(
    opportunity_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Opportunity).where(Opportunity.id == opportunity_id, Opportunity.user_id == user["user_id"])
    )
    opp = result.scalar_one_or_none()
    if not opp:
        from fastapi import HTTPException
        raise HTTPException(404, "Opportunity not found")
    opp.saved = not opp.saved
    return {"saved": opp.saved}

