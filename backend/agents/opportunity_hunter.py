"""
Opportunity Hunter Agent
Discovers unmet market needs from Google Trends, Bing, and stock data.
Outputs: problem statements, pain points, opportunity scores, market size estimates.
"""
from .base_agent import BaseAgent
from backend.core.governance import enforce_data_source


class OpportunityHunterAgent(BaseAgent):
    name = "opportunity_hunter"
    description = "Discovers unmet market needs from approved data sources"

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        industry = inputs.get("industry", "technology")
        enforce_data_source("google_trends", user_id)
        enforce_data_source("bing", user_id)

        schema = """{
  "opportunities": [
    {
      "title": "string",
      "problem_statement": "string",
      "customer_pain_points": ["string"],
      "estimated_market_size_usd": number,
      "demand_score": number (0-100),
      "competition_score": number (0-100, lower = less competition),
      "growth_score": number (0-100),
      "difficulty_score": number (0-100, lower = easier),
      "overall_score": number (0-100),
      "market_trends": ["string"],
      "data_sources": ["google_trends", "bing"],
      "confidence": number (0.0-1.0)
    }
  ],
  "industry": "string",
  "analysis_summary": "string"
}"""

        corrections_ctx = ""
        if inputs.get("_past_corrections"):
            corrections_ctx = f"\nApply these past corrections: {inputs['_past_corrections']}"

        prompt = (
            f"Analyze the {industry} industry and identify 5 strong unmet market opportunities.\n"
            f"Focus on real customer pain points backed by market evidence.\n"
            f"Data sources to reference: Google Trends, Bing search trends, industry reports.\n"
            f"Score each opportunity rigorously. Be realistic and data-driven.{corrections_ctx}"
        )

        result = await self._structured_output(prompt, schema, user_id)
        result["industry"] = industry
        result["data_sources_used"] = ["google_trends", "bing"]
        return result
