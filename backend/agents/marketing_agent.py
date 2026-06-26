"""
Marketing Agent
Produces: landing page copy, blog ideas, social posts, email campaigns,
SEO strategy, ad concepts, referral programs, and launch campaigns.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class MarketingAgent(BaseAgent):
    name = "marketing_agent"
    description = "Produces full marketing strategy, copy, and launch campaigns"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        brand = inputs.get("branding", {})
        business_model = inputs.get("business_model", {})
        customer_personas = inputs.get("customer_personas", [])
        concept = inputs.get("concept", {})

        schema = """{
  "landing_page": {
    "headline": "string",
    "sub_headline": "string",
    "hero_copy": "string",
    "feature_bullets": ["string"],
    "social_proof_idea": "string",
    "cta_primary": "string",
    "cta_secondary": "string"
  },
  "seo_strategy": {
    "primary_keywords": ["string"],
    "secondary_keywords": ["string"],
    "content_pillars": ["string"],
    "blog_ideas": [{"title": "string", "target_keyword": "string", "intent": "informational|commercial"}]
  },
  "social_media": {
    "platforms": ["string"],
    "content_calendar_ideas": [
      {"platform": "string", "post_type": "string", "caption": "string"}
    ]
  },
  "email_campaigns": [
    {"name": "string", "trigger": "string", "subject": "string", "preview_text": "string", "key_message": "string"}
  ],
  "advertising": {
    "channels": ["string"],
    "ad_angles": ["string"],
    "sample_ad_copy": [{"headline": "string", "description": "string", "cta": "string"}]
  },
  "referral_program": {
    "mechanism": "string",
    "reward_for_referrer": "string",
    "reward_for_referee": "string"
  },
  "launch_campaign": {
    "pre_launch": ["string"],
    "launch_day": ["string"],
    "post_launch": ["string"]
  },
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Create a complete, production-ready marketing strategy for:\n"
            f"Brand: {brand}\nConcept: {concept}\nPersonas: {customer_personas}\n"
            f"Business model: {business_model}\n\n"
            "Write compelling landing page copy. Define SEO strategy with real keywords. "
            "Plan social media content. Draft email campaigns. "
            "Design a referral program. Create a launch campaign timeline. "
            "Make every piece of copy specific and conversion-optimized."
        )

        return await self._structured_output(prompt, schema, user_id)
