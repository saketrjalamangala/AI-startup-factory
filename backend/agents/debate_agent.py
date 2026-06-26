"""
AI Debate Agent
Runs the AI Debate Mode: multiple AI roles (CEO, Investor, Customer, Engineer,
Marketer, Designer) each evaluate the startup and present their perspective.
Then a synthesis is produced.
"""
import asyncio
from .base_agent import BaseAgent
from backend.core.config import settings


DEBATE_ROLES = ["CEO", "Investor", "Customer", "Engineer", "Marketer", "Designer"]


class DebateAgent(BaseAgent):
    name = "debate_agent"
    description = "Runs AI Debate Mode — 6 roles debate the startup's strengths and weaknesses"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        startup = inputs.get("startup", {})
        roles = inputs.get("roles", DEBATE_ROLES)

        # Run all roles in parallel
        tasks = [self._evaluate_as_role(role, startup) for role in roles]
        evaluations = await asyncio.gather(*tasks, return_exceptions=True)

        role_results = []
        for role, eval_result in zip(roles, evaluations):
            if isinstance(eval_result, Exception):
                role_results.append({"role": role, "error": str(eval_result)})
            else:
                role_results.append({"role": role, **eval_result})

        synthesis = await self._synthesize(startup, role_results)

        return {
            "evaluations": role_results,
            "synthesis": synthesis,
            "debate_summary": synthesis.get("final_verdict", ""),
            "confidence": 0.85,
        }

    async def _evaluate_as_role(self, role: str, startup: dict) -> dict:
        role_context = {
            "CEO": "You are an experienced startup CEO. Evaluate strategic vision, team, and execution risk.",
            "Investor": "You are a venture capitalist. Evaluate market size, returns potential, and defensibility.",
            "Customer": "You are the target customer. Evaluate whether this product solves a real pain point you have.",
            "Engineer": "You are a senior software engineer. Evaluate technical feasibility, complexity, and build risk.",
            "Marketer": "You are a growth marketer. Evaluate go-to-market strategy, differentiation, and acquisition cost.",
            "Designer": "You are a UX designer. Evaluate user experience, simplicity, and product design approach.",
        }

        schema = """{
  "role": "string",
  "overall_verdict": "strongly_for|for|neutral|against|strongly_against",
  "score": number (0-100),
  "key_strengths": ["string"],
  "key_weaknesses": ["string"],
  "top_concern": "string",
  "recommendation": "string",
  "one_question_id_ask": "string"
}"""

        prompt = (
            f"{role_context.get(role, f'You are a {role}.')} "
            f"Evaluate this startup from your unique perspective:\n{startup}\n\n"
            "Be honest and critical. Your job is to find both opportunities and flaws."
        )
        return await self._structured_output(prompt, schema)

    async def _synthesize(self, startup: dict, evaluations: list) -> dict:
        schema = """{
  "consensus": "proceed|proceed_with_caution|significant_pivots_needed|do_not_proceed",
  "for_count": number,
  "against_count": number,
  "strongest_argument_for": "string",
  "strongest_argument_against": "string",
  "critical_questions_to_answer": ["string"],
  "recommended_next_steps": ["string"],
  "final_verdict": "string (2-3 sentences)",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Synthesize this multi-perspective startup debate:\nStartup: {startup}\n"
            f"Evaluations: {evaluations}\n\n"
            "Produce a balanced synthesis. Identify consensus and dissent. "
            "Give a clear final verdict and next steps."
        )
        return await self._structured_output(prompt, schema)
