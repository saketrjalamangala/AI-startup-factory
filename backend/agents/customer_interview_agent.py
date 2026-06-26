"""
Customer Interview Agent
Designs interview scripts, analyzes responses, extracts insights,
and identifies patterns that confirm or invalidate assumptions.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class CustomerInterviewAgent(BaseAgent):
    name = "customer_interview_agent"
    description = "Designs interview scripts and analyzes customer interview responses"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        personas = inputs.get("personas", [])
        existing_responses = inputs.get("responses", [])
        mode = inputs.get("mode", "design")  # design | analyze

        if mode == "design":
            return await self._design_interviews(concept, personas)
        return await self._analyze_responses(concept, existing_responses)

    async def _design_interviews(self, concept: dict, personas: list) -> dict:
        schema = """{
  "interview_guide": {
    "duration_minutes": number,
    "opening": "string",
    "sections": [
      {
        "name": "string",
        "purpose": "string",
        "questions": [
          {"question": "string", "type": "open|closed|scale", "follow_up": "string"}
        ]
      }
    ],
    "closing": "string"
  },
  "recruitment_criteria": ["string"],
  "target_interview_count": number,
  "channels_to_find_interviewees": ["string"],
  "assumptions_to_test": ["string"],
  "success_criteria": "string",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Design a rigorous customer discovery interview guide for:\n"
            f"Concept: {concept}\nPersonas: {personas}\n\n"
            "Focus on uncovering the truth — not validating assumptions. "
            "Use Mom Test principles: ask about past behavior, not hypothetical futures. "
            "Include questions that could disprove the idea. "
            "Organize into clear sections."
        )
        return await self._structured_output(prompt, schema)

    async def _analyze_responses(self, concept: dict, responses: list) -> dict:
        schema = """{
  "summary": "string",
  "validated_assumptions": ["string"],
  "invalidated_assumptions": ["string"],
  "surprising_insights": ["string"],
  "common_themes": [{"theme": "string", "frequency": number, "quotes": ["string"]}],
  "pain_points_confirmed": ["string"],
  "pain_points_not_mentioned": ["string"],
  "willingness_to_pay_signals": "strong|moderate|weak|none",
  "pivot_signals": ["string"],
  "proceed_recommendation": "proceed|pivot|stop",
  "reasoning": "string",
  "next_steps": ["string"],
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Analyze these customer interview responses for the concept:\n{concept}\n\n"
            f"Responses: {responses}\n\n"
            "Extract patterns, validate/invalidate assumptions, surface surprising insights. "
            "Give an honest recommendation: proceed, pivot, or stop. Be rigorous."
        )
        return await self._structured_output(prompt, schema)
