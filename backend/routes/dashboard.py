"""Dashboard routes — command center data."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.models.startup import Startup
from backend.models.opportunity import Opportunity
from backend.data import fetch_funding_heatmap, fetch_sector_performance
from backend.core.feedback import feedback_store

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Complete dashboard data in one request."""
    user_id = user["user_id"]

    # Opportunity feed (latest 10)
    opp_result = await db.execute(
        select(Opportunity).where(Opportunity.user_id == user_id)
        .order_by(Opportunity.overall_score.desc()).limit(10)
    )
    opportunities = opp_result.scalars().all()

    # Startup metrics
    startup_result = await db.execute(
        select(Startup).where(Startup.user_id == user_id, Startup.is_active == True)
    )
    startups = startup_result.scalars().all()

    # Saved ideas
    saved_result = await db.execute(
        select(Opportunity).where(Opportunity.user_id == user_id, Opportunity.saved == True).limit(5)
    )
    saved = saved_result.scalars().all()

    # Funding heatmap
    funding_heatmap = await fetch_funding_heatmap()

    # Agent feedback summary
    agent_ratings = feedback_store.summary()

    return {
        "opportunity_feed": [
            {
                "id": o.id,
                "title": o.title,
                "industry": o.industry,
                "overall_score": o.overall_score,
                "demand_score": o.demand_score,
                "growth_score": o.growth_score,
            }
            for o in opportunities
        ],
        "startup_summary": {
            "total": len(startups),
            "active": len([s for s in startups if s.stage != "paused"]),
            "avg_investor_readiness": (
                sum(s.investor_readiness_score for s in startups) / len(startups)
                if startups else 0
            ),
        },
        "startups": [
            {
                "id": s.id,
                "name": s.name or "Unnamed",
                "stage": s.stage,
                "investor_readiness_score": s.investor_readiness_score,
                "build_progress": s.build_progress,
            }
            for s in startups
        ],
        "saved_ideas": [
            {"id": o.id, "title": o.title, "industry": o.industry, "overall_score": o.overall_score}
            for o in saved
        ],
        "funding_heatmap": funding_heatmap.get("hot_sectors", []),
        "trending_industries": [
            s["sector"] for s in funding_heatmap.get("hot_sectors", [])[:5]
        ],
        "ai_recommendations": _generate_recommendations(opportunities, startups),
        "agent_performance": agent_ratings,
    }


def _generate_recommendations(opportunities, startups) -> list[str]:
    recs = []
    if opportunities:
        top = opportunities[0]
        recs.append(f"Top opportunity: {top.title} (score: {top.overall_score:.0f}/100)")
    if startups:
        low_progress = [s for s in startups if not all(s.build_progress.values())]
        if low_progress:
            recs.append(f"Continue building: {low_progress[0].name or 'your startup'}")
    if not opportunities:
        recs.append("Run opportunity discovery to find your first startup idea")
    return recs
