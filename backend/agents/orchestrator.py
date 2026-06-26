"""
Agent Orchestrator
Manages the full lifecycle of 100+ concurrent sub-agents.
Controls concurrency, validates every output via ValidationAgent,
logs all actions, and collects feedback.
"""
import asyncio
from typing import Any
from .base_agent import BaseAgent
from .opportunity_hunter import OpportunityHunterAgent
from .market_analyst import MarketAnalystAgent
from .startup_generator import StartupGeneratorAgent
from .business_architect import BusinessArchitectAgent
from .product_designer import ProductDesignerAgent
from .branding_agent import BrandingAgent
from .marketing_agent import MarketingAgent
from .financial_agent import FinancialAgent
from .legal_agent import LegalComplianceAgent
from .investor_readiness_agent import InvestorReadinessAgent
from .execution_coach import ExecutionCoachAgent
from .growth_agent import GrowthAgent
from .validation_agent import ValidationAgent
from .customer_interview_agent import CustomerInterviewAgent
from .survey_agent import SurveyAgent
from .landing_page_test_agent import LandingPageTestAgent
from .pricing_experiment_agent import PricingExperimentAgent
from .prototype_feedback_agent import PrototypeFeedbackAgent
from .debate_agent import DebateAgent
from backend.core.config import settings
from backend.core.logger import app_logger


class AgentOrchestrator:
    """
    Central hub for all agent execution.
    - Semaphore limits concurrency to MAX_CONCURRENT_AGENTS
    - Every agent output goes through ValidationAgent
    - Parallel agents run with asyncio.gather
    """

    def __init__(self):
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_agents)
        self._validation_agent = ValidationAgent()

        # Registry of all agents
        self._agents: dict[str, BaseAgent] = {
            "opportunity_hunter": OpportunityHunterAgent(),
            "market_analyst": MarketAnalystAgent(),
            "startup_generator": StartupGeneratorAgent(),
            "business_architect": BusinessArchitectAgent(),
            "product_designer": ProductDesignerAgent(),
            "branding_agent": BrandingAgent(),
            "marketing_agent": MarketingAgent(),
            "financial_agent": FinancialAgent(),
            "legal_agent": LegalComplianceAgent(),
            "investor_readiness_agent": InvestorReadinessAgent(),
            "execution_coach": ExecutionCoachAgent(),
            "growth_agent": GrowthAgent(),
            "customer_interview_agent": CustomerInterviewAgent(),
            "survey_agent": SurveyAgent(),
            "landing_page_test_agent": LandingPageTestAgent(),
            "pricing_experiment_agent": PricingExperimentAgent(),
            "prototype_feedback_agent": PrototypeFeedbackAgent(),
            "debate_agent": DebateAgent(),
            "validation_agent": self._validation_agent,
        }

        # Inject semaphore into every agent
        for agent in self._agents.values():
            agent._semaphore = self._semaphore

    @property
    def available_agents(self) -> list[str]:
        return list(self._agents.keys())

    async def run_agent(
        self,
        agent_name: str,
        inputs: dict,
        startup_id: str | None = None,
        user_id: str | None = None,
        validate_output: bool = True,
    ) -> dict:
        """Run a single agent, optionally validate output, and return result."""
        agent = self._agents.get(agent_name)
        if not agent:
            raise ValueError(f"Unknown agent: {agent_name}. Available: {self.available_agents}")

        result = await agent.run(inputs, startup_id=startup_id, user_id=user_id)

        if validate_output and agent_name != "validation_agent":
            validation = await self._run_validation(agent_name, result, user_id)
            result["_validation"] = validation
            if not validation.get("passed"):
                result["_corrected_output"] = validation.get("corrected_output", result)

        return result

    async def run_agents_parallel(
        self,
        agent_tasks: list[dict],
        startup_id: str | None = None,
        user_id: str | None = None,
    ) -> dict[str, Any]:
        """
        Run multiple agents concurrently. Each task dict:
          {"agent": "agent_name", "inputs": {...}}
        Returns: {"agent_name": result, ...}
        """
        tasks = [
            self.run_agent(
                t["agent"],
                t["inputs"],
                startup_id=startup_id,
                user_id=user_id,
            )
            for t in agent_tasks
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        return {
            t["agent"]: (
                r if not isinstance(r, Exception)
                else {"error": str(r), "agent": t["agent"]}
            )
            for t, r in zip(agent_tasks, results)
        }

    async def run_full_startup_pipeline(
        self,
        industry: str,
        startup_id: str,
        user_id: str,
    ) -> dict:
        """
        Run the complete startup discovery → launch pipeline.
        Stages run sequentially; within each stage, agents run in parallel.
        """
        app_logger.info(f"Starting full pipeline for industry={industry} startup={startup_id}")

        # Stage 1: Discovery
        discovery = await self.run_agents_parallel(
            [{"agent": "opportunity_hunter", "inputs": {"industry": industry}}],
            startup_id=startup_id,
            user_id=user_id,
        )
        opportunities = discovery.get("opportunity_hunter", {}).get("opportunities", [])
        top_opportunity = opportunities[0] if opportunities else {}

        # Stage 2: Analysis (parallel)
        analysis = await self.run_agents_parallel(
            [
                {"agent": "market_analyst", "inputs": {"opportunity": top_opportunity}},
                {"agent": "startup_generator", "inputs": {"opportunity": top_opportunity, "count": 5}},
            ],
            startup_id=startup_id,
            user_id=user_id,
        )
        market = analysis.get("market_analyst", {})
        concepts = analysis.get("startup_generator", {}).get("concepts", [])
        top_concept = concepts[0] if concepts else {}

        # Stage 3: Business design (parallel)
        design = await self.run_agents_parallel(
            [
                {"agent": "business_architect", "inputs": {"concept": top_concept, "market_analysis": market}},
                {"agent": "branding_agent", "inputs": {"concept": top_concept, "industry": industry}},
            ],
            startup_id=startup_id,
            user_id=user_id,
        )
        biz = design.get("business_architect", {})
        brand = design.get("branding_agent", {})

        # Stage 4: Product + Marketing + Legal (parallel)
        build = await self.run_agents_parallel(
            [
                {"agent": "product_designer", "inputs": {"concept": top_concept, "business_model": biz}},
                {"agent": "marketing_agent", "inputs": {"concept": top_concept, "branding": brand, "business_model": biz}},
                {"agent": "legal_agent", "inputs": {"concept": top_concept, "industry": industry}},
                {"agent": "financial_agent", "inputs": {"concept": top_concept, "business_model": biz}},
            ],
            startup_id=startup_id,
            user_id=user_id,
        )

        return {
            "stage_discovery": discovery,
            "stage_analysis": analysis,
            "stage_design": design,
            "stage_build": build,
            "top_opportunity": top_opportunity,
            "top_concept": top_concept,
            "market_analysis": market,
            "business_model": biz,
            "branding": brand,
            "product": build.get("product_designer", {}),
            "marketing": build.get("marketing_agent", {}),
            "legal": build.get("legal_agent", {}),
            "financials": build.get("financial_agent", {}),
        }

    async def _run_validation(self, agent_name: str, output: dict, user_id: str | None) -> dict:
        try:
            return await self._validation_agent.run(
                inputs={
                    "target_agent": agent_name,
                    "output": output,
                    "data_sources": output.get("data_sources_used", []),
                },
                user_id=user_id,
                skip_plan=True,
            )
        except Exception as exc:
            app_logger.error(f"Validation failed for {agent_name}: {exc}")
            return {"passed": False, "trust_score": 0, "error": str(exc)}


# Singleton
orchestrator = AgentOrchestrator()
