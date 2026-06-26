"""
Landing Page Test Agent
Designs A/B test frameworks for landing pages, analyzes conversion data,
and recommends copy/design improvements.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class LandingPageTestAgent(BaseAgent):
    name = "landing_page_test_agent"
    description = "Designs and analyzes landing page tests to validate demand"
    model = settings.openai_fast_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        marketing = inputs.get("marketing", {})
        test_results = inputs.get("test_results", {})
        mode = inputs.get("mode", "design")

        if mode == "design":
            return await self._design_test(concept, marketing)
        return await self._analyze_results(concept, test_results)

    async def _design_test(self, concept: dict, marketing: dict) -> dict:
        schema = """{
  "page_structure": {
    "headline_variants": ["string"],
    "sub_headline_variants": ["string"],
    "hero_section": "string",
    "value_props": ["string"],
    "social_proof_elements": ["string"],
    "cta_variants": ["string"],
    "pricing_section": "string"
  },
  "ab_tests": [
    {"element": "string", "variant_a": "string", "variant_b": "string", "hypothesis": "string"}
  ],
  "traffic_sources": ["string"],
  "budget_estimate_usd": number,
  "success_metric": "string",
  "target_conversion_rate_percent": number,
  "duration_days": number,
  "tools_recommended": ["string"],
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Design a landing page test framework to validate demand for:\n{concept}\n"
            f"Marketing context: {marketing}\n\n"
            "Define the page structure, A/B test variants, traffic sources, "
            "success metrics, and tools. Keep the budget lean for pre-launch validation."
        )
        return await self._structured_output(prompt, schema)

    async def _analyze_results(self, concept: dict, results: dict) -> dict:
        schema = """{
  "visitors": number,
  "conversion_rate_percent": number,
  "benchmark_conversion_rate_percent": number,
  "demand_signal": "strong|moderate|weak|none",
  "winning_variants": ["string"],
  "cac_estimate_usd": number,
  "insights": ["string"],
  "recommendation": "proceed|pivot|stop|more_testing",
  "next_experiments": ["string"],
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Analyze landing page test results for:\n{concept}\nResults: {results}\n\n"
            "Assess conversion rate vs benchmarks. Signal demand strength. "
            "Identify winning variants. Recommend next steps."
        )
        return await self._structured_output(prompt, schema)
