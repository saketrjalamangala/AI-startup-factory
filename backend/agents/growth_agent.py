"""
Growth Agent
Monitors key metrics post-launch. Identifies churn, pricing opportunities,
feature requests, marketing performance, CAC, retention. Recommends experiments.
"""
from .base_agent import BaseAgent
from backend.core.config import settings
from backend.core.governance import enforce_data_source


class GrowthAgent(BaseAgent):
    name = "growth_agent"
    description = "Post-launch growth monitoring and experiment recommendations"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        metrics = inputs.get("metrics", {})
        startup = inputs.get("startup", {})
        time_period = inputs.get("time_period", "last_30_days")
        enforce_data_source("google", user_id)

        schema = """{
  "health_score": number (0-100),
  "metric_analysis": {
    "revenue_trend": "growing|flat|declining",
    "churn_rate_percent": number,
    "churn_risk_segments": ["string"],
    "mrr_usd": number,
    "mrr_growth_percent": number,
    "cac_usd": number,
    "ltv_usd": number,
    "nps_estimate": number,
    "activation_rate_percent": number,
    "retention_30d_percent": number,
    "retention_90d_percent": number
  },
  "top_issues": [
    {"issue": "string", "severity": "critical|high|medium|low", "impact": "string"}
  ],
  "pricing_opportunities": ["string"],
  "feature_requests_detected": ["string"],
  "marketing_performance": {
    "best_channel": "string",
    "worst_channel": "string",
    "recommendations": ["string"]
  },
  "growth_experiments": [
    {
      "name": "string",
      "hypothesis": "string",
      "metric_to_improve": "string",
      "effort": "low|medium|high",
      "expected_impact": "low|medium|high",
      "how_to_test": "string",
      "duration_days": number
    }
  ],
  "acquisition_recommendations": ["string"],
  "retention_recommendations": ["string"],
  "next_growth_milestone": "string",
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Analyze growth metrics for this startup:\nStartup: {startup}\n"
            f"Current metrics: {metrics}\nTime period: {time_period}\n\n"
            "Identify churn patterns. Spot pricing opportunities. "
            "Analyze marketing channel performance. "
            "Recommend 5 specific growth experiments with clear hypotheses. "
            "Prioritize by effort vs impact. Be data-driven and specific."
        )

        return await self._structured_output(prompt, schema, user_id)
