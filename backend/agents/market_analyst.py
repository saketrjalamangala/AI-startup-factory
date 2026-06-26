"""
Market Analyst Agent
Evaluates an opportunity: market size, growth, competition, willingness to pay, risks.
Outputs a comprehensive Startup Score.
"""
from .base_agent import BaseAgent
from backend.core.governance import enforce_data_source
from backend.core.config import settings


class MarketAnalystAgent(BaseAgent):
    name = "market_analyst"
    description = "Deep market evaluation and Startup Score generation"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        opportunity = inputs.get("opportunity", {})
        enforce_data_source("google_trends", user_id)
        enforce_data_source("stocks", user_id)

        schema = """{
  "startup_score": {
    "demand": number (0-100),
    "competition": number (0-100, lower = less competition),
    "growth": number (0-100),
    "difficulty": number (0-100, lower = easier),
    "overall": number (0-100)
  },
  "market_size": {
    "tam_usd": number,
    "sam_usd": number,
    "som_usd": number,
    "tam_label": "string",
    "sam_label": "string",
    "som_label": "string"
  },
  "growth_rate_percent": number,
  "customer_willingness_to_pay": {
    "low_usd": number,
    "median_usd": number,
    "high_usd": number
  },
  "competitive_intensity": "low|medium|high",
  "barriers_to_entry": ["string"],
  "key_risks": ["string"],
  "opportunities": ["string"],
  "competitor_analysis": [
    {"name": "string", "market_share_percent": number, "weakness": "string"}
  ],
  "recommendation": "string",
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Perform a rigorous market analysis for this opportunity:\n{opportunity}\n\n"
            "Evaluate: TAM/SAM/SOM, growth rate, customer willingness to pay, "
            "competitive intensity, barriers to entry, key risks, and top competitors. "
            "Score demand, competition (lower = better), growth, and difficulty (lower = better). "
            "Be precise with numbers. Reference Google Trends and stock market data where relevant."
        )

        result = await self._structured_output(prompt, schema, user_id)
        opp_title = opportunity.get("title", "") if isinstance(opportunity, dict) else str(opportunity)
        result["opportunity_title"] = opp_title
        return result
