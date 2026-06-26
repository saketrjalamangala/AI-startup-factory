"""
Financial Agent
Builds financial models: revenue projections, burn rate, pricing scenarios,
break-even analysis, hiring plan, cash flow, and funding needs.
Provides optimistic, expected, and conservative scenarios.
"""
from .base_agent import BaseAgent
from backend.core.config import settings
from backend.core.governance import enforce_data_source


class FinancialAgent(BaseAgent):
    name = "financial_agent"
    description = "Builds detailed financial models with three scenario projections"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        business_model = inputs.get("business_model", {})
        pricing = inputs.get("pricing", {})
        concept = inputs.get("concept", {})
        enforce_data_source("stocks", user_id)

        schema = """{
  "scenarios": {
    "conservative": {
      "monthly_revenue_year1": [number],
      "monthly_revenue_year2": [number],
      "monthly_revenue_year3": [number],
      "total_year1_revenue_usd": number,
      "total_year2_revenue_usd": number,
      "total_year3_revenue_usd": number,
      "assumptions": ["string"]
    },
    "expected": {
      "monthly_revenue_year1": [number],
      "monthly_revenue_year2": [number],
      "monthly_revenue_year3": [number],
      "total_year1_revenue_usd": number,
      "total_year2_revenue_usd": number,
      "total_year3_revenue_usd": number,
      "assumptions": ["string"]
    },
    "optimistic": {
      "monthly_revenue_year1": [number],
      "monthly_revenue_year2": [number],
      "monthly_revenue_year3": [number],
      "total_year1_revenue_usd": number,
      "total_year2_revenue_usd": number,
      "total_year3_revenue_usd": number,
      "assumptions": ["string"]
    }
  },
  "cost_structure": {
    "one_time_costs": [{"item": "string", "cost_usd": number}],
    "monthly_fixed_costs": [{"item": "string", "monthly_usd": number}],
    "variable_cost_per_customer_usd": number,
    "total_startup_cost_usd": number
  },
  "burn_rate": {
    "monthly_burn_usd": number,
    "runway_months_at_500k": number,
    "runway_months_at_1m": number
  },
  "break_even": {
    "customers_needed": number,
    "months_to_break_even_expected": number,
    "monthly_revenue_at_break_even_usd": number
  },
  "hiring_plan": {
    "month_1_to_6": ["string"],
    "month_7_to_12": ["string"],
    "year_2": ["string"]
  },
  "funding_needs": {
    "bootstrap_feasible": true,
    "recommended_raise_usd": number,
    "use_of_funds": [{"category": "string", "percentage": number}],
    "funding_type": "bootstrapped|pre-seed|seed|series-a"
  },
  "key_metrics": {
    "ltv_usd": number,
    "cac_usd": number,
    "ltv_cac_ratio": number,
    "gross_margin_percent": number,
    "payback_period_months": number
  },
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Build a rigorous 3-year financial model for:\nConcept: {concept}\n"
            f"Business model: {business_model}\nPricing: {pricing}\n\n"
            "IMPORTANT: Do NOT guarantee returns. Present realistic ranges. "
            "Include three scenarios: conservative, expected, optimistic. "
            "Provide month-by-month revenue for year 1 (12 numbers). "
            "Calculate burn rate, break-even, LTV, CAC, and funding needs. "
            "Design a practical hiring plan. Be precise with all numbers."
        )

        result = await self._structured_output(prompt, schema, user_id)
        # Governance: remove any guarantee language
        result["disclaimer"] = (
            "Financial projections are estimates only and do not constitute financial advice. "
            "Actual results may differ materially. Consult a financial advisor before making investment decisions."
        )
        return result
