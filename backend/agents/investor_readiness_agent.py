"""
Investor Readiness Agent
Generates: pitch deck outline, executive summary, problem/solution,
market analysis, GTM strategy, financial highlights, and investor FAQs.
Scores overall investor readiness (0-100).
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class InvestorReadinessAgent(BaseAgent):
    name = "investor_readiness_agent"
    description = "Generates pitch deck, investor materials, and readiness score"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        startup = inputs.get("startup", {})
        financials = inputs.get("financials", {})
        market_analysis = inputs.get("market_analysis", {})

        schema = """{
  "readiness_score": number (0-100),
  "readiness_breakdown": {
    "problem_clarity": number (0-100),
    "market_size_evidence": number (0-100),
    "solution_differentiation": number (0-100),
    "business_model_strength": number (0-100),
    "team_completeness": number (0-100),
    "financial_rigor": number (0-100),
    "traction": number (0-100)
  },
  "pitch_deck_outline": [
    {"slide": number, "title": "string", "key_points": ["string"], "data_to_include": ["string"]}
  ],
  "executive_summary": "string (2-3 paragraphs)",
  "problem_statement": "string",
  "solution_description": "string",
  "market_opportunity": "string",
  "go_to_market_summary": "string",
  "financial_highlights": {
    "revenue_year1_usd": number,
    "revenue_year3_usd": number,
    "gross_margin_percent": number,
    "funding_ask_usd": number,
    "use_of_funds": [{"category": "string", "percentage": number}]
  },
  "investor_faqs": [
    {"question": "string", "suggested_answer": "string"}
  ],
  "gaps_to_address": ["string"],
  "comparable_companies": [{"name": "string", "relevance": "string", "outcome": "string"}],
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Generate a comprehensive investor readiness package for this startup:\n"
            f"Startup info: {startup}\nFinancials: {financials}\nMarket: {market_analysis}\n\n"
            "Create a 10-slide pitch deck outline with specific content for each slide. "
            "Write a compelling executive summary. Score investor readiness by dimension. "
            "Generate realistic investor FAQs with strong answers. "
            "Identify gaps that need to be addressed before fundraising. "
            "Reference comparable companies and their outcomes."
        )

        return await self._structured_output(prompt, schema, user_id)
