"""Agent control routes — run, list, and get status of agents."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from backend.core.security import get_current_user
from backend.agents.orchestrator import orchestrator

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("")
async def list_agents(user: dict = Depends(get_current_user)):
    """List all available agents with their descriptions."""
    agents_info = {
        "opportunity_hunter": "Discovers unmet market needs from Google Trends, Bing, and stocks",
        "market_analyst": "Deep market evaluation — TAM/SAM/SOM, competition, risk assessment",
        "startup_generator": "Generates 5 distinct startup concepts from one opportunity",
        "business_architect": "Designs complete business model canvas and pricing strategy",
        "product_designer": "Creates MVP, user stories, wireframes, and product roadmap",
        "branding_agent": "Builds brand identity: names, colors, voice, guidelines",
        "marketing_agent": "Full marketing strategy: landing page, SEO, email, social, ads",
        "financial_agent": "3-year financial model with 3 scenarios, burn rate, funding needs",
        "legal_agent": "Legal and compliance guidance (educational — always recommend attorney)",
        "investor_readiness_agent": "Pitch deck, executive summary, readiness score",
        "execution_coach": "Daily missions and sprint plans to drive execution",
        "growth_agent": "Post-launch metric monitoring and growth experiments",
        "customer_interview_agent": "Interview scripts and analysis for customer discovery",
        "survey_agent": "Survey design and response analysis for market validation",
        "landing_page_test_agent": "Landing page A/B test design and conversion analysis",
        "pricing_experiment_agent": "Pricing experiment design and optimal price discovery",
        "prototype_feedback_agent": "Usability sessions and product improvement prioritization",
        "debate_agent": "AI Debate Mode — CEO, Investor, Customer, Engineer, Marketer, Designer",
        "validation_agent": "Meta-agent: validates all agent outputs for accuracy and governance",
    }
    return {"agents": [{"name": k, "description": v} for k, v in agents_info.items()]}


class RunAgentRequest(BaseModel):
    agent_name: str
    inputs: dict = {}
    startup_id: str | None = None
    validate_output: bool = True


@router.post("/run")
async def run_agent(
    body: RunAgentRequest,
    user: dict = Depends(get_current_user),
):
    """Run any agent with custom inputs."""
    if body.agent_name not in orchestrator.available_agents:
        raise HTTPException(400, f"Unknown agent: {body.agent_name}")

    result = await orchestrator.run_agent(
        body.agent_name,
        body.inputs,
        startup_id=body.startup_id,
        user_id=user["user_id"],
        validate_output=body.validate_output,
    )
    return result


class ParallelRunRequest(BaseModel):
    tasks: list[dict]  # [{"agent": "name", "inputs": {...}}]
    startup_id: str | None = None


@router.post("/run-parallel")
async def run_parallel_agents(
    body: ParallelRunRequest,
    user: dict = Depends(get_current_user),
):
    """Run multiple agents concurrently."""
    result = await orchestrator.run_agents_parallel(
        body.tasks,
        startup_id=body.startup_id,
        user_id=user["user_id"],
    )
    return result
