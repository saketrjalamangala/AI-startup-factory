"""
Branding Agent
Creates: company names, logo concepts, color palettes, typography,
voice & tone, taglines, domain suggestions, and brand guidelines.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class BrandingAgent(BaseAgent):
    name = "branding_agent"
    description = "Creates complete brand identity including names, colors, tone, and guidelines"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        customer_personas = inputs.get("customer_personas", [])
        industry = inputs.get("industry", "technology")

        schema = """{
  "name_options": [
    {
      "name": "string",
      "rationale": "string",
      "domain_availability_note": "string",
      "score": number (0-100)
    }
  ],
  "recommended_name": "string",
  "tagline_options": ["string"],
  "recommended_tagline": "string",
  "logo_concept": {
    "style": "string (e.g. wordmark, lettermark, abstract)",
    "icon_description": "string",
    "symbolism": "string"
  },
  "color_palette": {
    "primary": {"hex": "string", "name": "string", "emotion": "string"},
    "secondary": {"hex": "string", "name": "string", "emotion": "string"},
    "accent": {"hex": "string", "name": "string", "emotion": "string"},
    "neutral": {"hex": "string", "name": "string"}
  },
  "typography": {
    "heading_font": "string",
    "body_font": "string",
    "rationale": "string"
  },
  "brand_voice": {
    "personality_traits": ["string"],
    "tone": "string",
    "do": ["string"],
    "dont": ["string"]
  },
  "domain_suggestions": ["string"],
  "brand_guidelines_summary": "string",
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Create a complete brand identity for this startup:\nConcept: {concept}\n"
            f"Industry: {industry}\nTarget personas: {customer_personas}\n\n"
            "Generate 5 creative name options (short, memorable, domain-friendly). "
            "Design color palette that matches the brand personality. "
            "Define voice and tone guidelines. Suggest taglines. "
            "Make everything cohesive and market-ready."
        )

        return await self._structured_output(prompt, schema, user_id)
