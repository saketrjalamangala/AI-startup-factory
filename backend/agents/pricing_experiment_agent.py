"""
Pricing Experiment Agent
Designs pricing experiments (price sensitivity, willingness to pay, anchoring),
analyzes results, and recommends optimal pricing strategy.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class PricingExperimentAgent(BaseAgent):
    name = "pricing_experiment_agent"
    description = "Designs and analyzes pricing experiments to find optimal price points"
    model = settings.openai_fast_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        business_model = inputs.get("business_model", {})
        experiment_results = inputs.get("results", {})
        mode = inputs.get("mode", "design")

        if mode == "design":
            return await self._design_experiment(concept, business_model)
        return await self._analyze_results(concept, experiment_results)

    async def _design_experiment(self, concept: dict, business_model: dict) -> dict:
        schema = """{
  "price_sensitivity_test": {
    "method": "Van Westendorp|Gabor-Granger|Conjoint",
    "questions": ["string"],
    "price_points_to_test": [number]
  },
  "pricing_page_variants": [
    {
      "variant": "string",
      "anchor_price_usd": number,
      "tiers": [{"name": "string", "price_usd": number, "highlighted": true}]
    }
  ],
  "experiment_duration_days": number,
  "sample_size_needed": number,
  "tools": ["string"],
  "success_criteria": "string",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Design a pricing experiment for:\nConcept: {concept}\nBusiness model: {business_model}\n\n"
            "Use proven methods (Van Westendorp or Gabor-Granger). "
            "Design pricing page variants with anchoring strategies. "
            "Specify exact price points to test."
        )
        return await self._structured_output(prompt, schema)

    async def _analyze_results(self, concept: dict, results: dict) -> dict:
        schema = """{
  "acceptable_price_range": {"min_usd": number, "max_usd": number},
  "optimal_price_usd": number,
  "price_sensitivity": "low|medium|high",
  "anchoring_effect_observed": true,
  "recommended_pricing_strategy": "string",
  "recommended_tiers": [{"name": "string", "price_usd": number, "target_segment": "string"}],
  "revenue_impact": "string",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Analyze pricing experiment results for:\n{concept}\nResults: {results}\n\n"
            "Determine optimal price point, acceptable range, sensitivity, "
            "and give final pricing recommendations."
        )
        return await self._structured_output(prompt, schema)
