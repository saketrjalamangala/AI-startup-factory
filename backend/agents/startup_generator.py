"""
Startup Generator Agent
Creates multiple distinct business concepts from a single opportunity.
Each concept is independently scored and described.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class StartupGeneratorAgent(BaseAgent):
    name = "startup_generator"
    description = "Generates multiple scored startup concepts from one opportunity"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        opportunity = inputs.get("opportunity", {})
        market_analysis = inputs.get("market_analysis", {})
        count = inputs.get("count", 5)

        schema = f"""{{
  "concepts": [
    {{
      "name": "string",
      "concept_type": "string (e.g. SaaS platform, marketplace, service, hardware)",
      "tagline": "string (one sentence)",
      "description": "string (2-3 sentences)",
      "target_customer": "string",
      "unique_value_proposition": "string",
      "revenue_model": "string",
      "estimated_startup_cost_usd": number,
      "time_to_mvp_weeks": number,
      "overall_score": number (0-100),
      "pros": ["string"],
      "cons": ["string"],
      "confidence": number (0.0-1.0)
    }}
  ],
  "top_recommendation": "string (name of recommended concept)",
  "reasoning": "string"
}}"""

        prompt = (
            f"Given this market opportunity:\n{opportunity}\n\n"
            f"And this market analysis:\n{market_analysis}\n\n"
            f"Generate {count} distinct startup concepts that solve the core problem. "
            "Make each concept substantially different in approach (e.g., SaaS, marketplace, service, "
            "hardware, community). Score each rigorously. Recommend the strongest one with reasoning."
        )

        return await self._structured_output(prompt, schema, user_id)
