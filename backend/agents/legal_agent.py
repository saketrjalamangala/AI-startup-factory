"""
Legal & Compliance Agent
Guides on: business structure, trademarks, privacy, ToS, licensing.
ALWAYS recommends consulting qualified professionals — never provides definitive legal advice.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class LegalComplianceAgent(BaseAgent):
    name = "legal_agent"
    description = "Legal and compliance guidance — always recommends professional consultation"
    model = settings.openai_primary_model

    # Hard-coded disclaimer — governance requirement
    DISCLAIMER = (
        "⚠️ This is general educational information only and does NOT constitute legal advice. "
        "Laws vary by jurisdiction and change over time. "
        "Always consult a qualified attorney before making legal decisions."
    )

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        industry = inputs.get("industry", "technology")
        country = inputs.get("country", "United States")
        business_model = inputs.get("business_model", {})

        schema = """{
  "business_structure": {
    "recommended": "string (LLC|C-Corp|S-Corp|Sole Proprietor|Partnership)",
    "rationale": "string",
    "alternatives": ["string"],
    "formation_steps": ["string"],
    "estimated_formation_cost_usd": number
  },
  "intellectual_property": {
    "trademark_checklist": ["string"],
    "patent_considerations": "string",
    "copyright_notes": "string",
    "trade_secret_tips": ["string"]
  },
  "data_privacy": {
    "applicable_regulations": ["string"],
    "gdpr_applicable": true,
    "ccpa_applicable": true,
    "privacy_policy_checklist": ["string"],
    "data_retention_guidance": "string"
  },
  "contracts_needed": [
    {"document": "string", "purpose": "string", "urgency": "immediate|soon|later"}
  ],
  "industry_specific_compliance": ["string"],
  "licensing_requirements": ["string"],
  "employee_considerations": ["string"],
  "insurance_recommendations": ["string"],
  "immediate_action_items": ["string"]
}"""

        prompt = (
            f"Provide general legal and compliance guidance for this startup:\n"
            f"Concept: {concept}\nIndustry: {industry}\nCountry: {country}\n"
            f"Business model: {business_model}\n\n"
            "IMPORTANT: Frame everything as general educational information. "
            "Never make definitive legal determinations. "
            "Always note that a qualified attorney should be consulted. "
            "Focus on practical checklists the founder needs to be aware of."
        )

        result = await self._structured_output(prompt, schema, user_id)
        result["disclaimer"] = self.DISCLAIMER
        result["confidence"] = 0.7  # Legal is always lower confidence
        return result
