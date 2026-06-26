"""
Product Designer Agent
Produces: feature list, user stories, wireframe descriptions, product roadmap,
MVP definition, and V2/V3 plans.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class ProductDesignerAgent(BaseAgent):
    name = "product_designer"
    description = "Designs the product: MVP, roadmap, features, and user stories"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        business_model = inputs.get("business_model", {})
        customer_personas = inputs.get("customer_personas", [])

        schema = """{
  "mvp": {
    "definition": "string",
    "core_features": [
      {
        "name": "string",
        "description": "string",
        "user_story": "As a [role], I want to [action] so that [benefit]",
        "priority": "must-have|should-have|nice-to-have",
        "estimated_dev_weeks": number
      }
    ],
    "excluded_from_mvp": ["string"],
    "success_metrics": ["string"],
    "total_estimated_dev_weeks": number
  },
  "wireframe_descriptions": [
    {
      "screen_name": "string",
      "purpose": "string",
      "key_elements": ["string"],
      "user_flow": "string"
    }
  ],
  "product_roadmap": {
    "v1_mvp": {"duration_weeks": number, "milestone": "string", "features": ["string"]},
    "v2": {"duration_weeks": number, "milestone": "string", "features": ["string"]},
    "v3": {"duration_weeks": number, "milestone": "string", "features": ["string"]}
  },
  "tech_stack_recommendation": {
    "frontend": "string",
    "backend": "string",
    "database": "string",
    "infrastructure": "string",
    "rationale": "string"
  },
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Design the product for this startup:\nConcept: {concept}\n"
            f"Business model: {business_model}\nPersonas: {customer_personas}\n\n"
            "Define the MVP precisely. Write user stories. Describe key screens. "
            "Create a V1 → V2 → V3 roadmap. Recommend a practical tech stack. "
            "Only include features that directly solve the core problem in V1."
        )

        return await self._structured_output(prompt, schema, user_id)
