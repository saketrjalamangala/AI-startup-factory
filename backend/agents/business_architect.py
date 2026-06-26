"""
Business Architect Agent
Creates: business model, pricing, revenue streams, cost structure,
customer segments, distribution strategy, and competitive positioning.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class BusinessArchitectAgent(BaseAgent):
    name = "business_architect"
    description = "Designs complete business model and go-to-market strategy"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        market_analysis = inputs.get("market_analysis", {})

        schema = """{
  "business_model_canvas": {
    "value_propositions": ["string"],
    "customer_segments": [
      {"name": "string", "description": "string", "size_estimate": "string", "pain_level": "high|medium|low"}
    ],
    "channels": ["string"],
    "customer_relationships": ["string"],
    "revenue_streams": [
      {"name": "string", "type": "string", "percentage_of_revenue": number}
    ],
    "key_resources": ["string"],
    "key_activities": ["string"],
    "key_partnerships": ["string"],
    "cost_structure": [
      {"category": "string", "monthly_usd": number, "is_fixed": true}
    ]
  },
  "pricing_strategy": {
    "model": "string (e.g. freemium, subscription, usage-based, one-time)",
    "tiers": [
      {"name": "string", "price_usd_monthly": number, "features": ["string"]}
    ],
    "rationale": "string"
  },
  "distribution_strategy": {
    "primary_channels": ["string"],
    "sales_motion": "string (PLG|SLG|channel)",
    "geographic_focus": "string"
  },
  "competitive_positioning": {
    "positioning_statement": "string",
    "differentiators": ["string"],
    "moat": "string"
  },
  "customer_personas": [
    {
      "name": "string",
      "age_range": "string",
      "job_title": "string",
      "goals": ["string"],
      "frustrations": ["string"],
      "preferred_channels": ["string"]
    }
  ],
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Design a complete, rigorous business model for this startup concept:\n{concept}\n\n"
            f"Market analysis context:\n{market_analysis}\n\n"
            "Fill the full Business Model Canvas. Design pricing tiers. "
            "Define customer segments and detailed personas. "
            "Outline distribution strategy and competitive positioning. "
            "Be specific with numbers where possible."
        )

        return await self._structured_output(prompt, schema, user_id)
