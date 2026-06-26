"""
Survey Agent
Designs market validation surveys, analyzes responses, and summarizes demand signals.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class SurveyAgent(BaseAgent):
    name = "survey_agent"
    description = "Designs validation surveys and analyzes responses for demand signals"
    model = settings.openai_fast_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        responses = inputs.get("responses", [])
        mode = inputs.get("mode", "design")

        if mode == "design":
            return await self._design_survey(concept)
        return await self._analyze_survey(concept, responses)

    async def _design_survey(self, concept: dict) -> dict:
        schema = """{
  "survey": {
    "title": "string",
    "intro": "string",
    "questions": [
      {
        "id": number,
        "question": "string",
        "type": "multiple_choice|likert|open_ended|yes_no|ranking",
        "options": ["string"],
        "required": true
      }
    ],
    "estimated_minutes": number
  },
  "distribution_channels": ["string"],
  "target_respondents": number,
  "key_metrics_to_measure": ["string"],
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Design a concise market validation survey for:\nConcept: {concept}\n\n"
            "Keep it under 10 questions. Mix question types. "
            "Measure: problem severity, current solutions, willingness to pay, frequency. "
            "Make it engaging enough that people actually complete it."
        )
        return await self._structured_output(prompt, schema)

    async def _analyze_survey(self, concept: dict, responses: list) -> dict:
        schema = """{
  "respondent_count": number,
  "problem_severity_score": number (0-10),
  "market_demand_signal": "strong|moderate|weak|none",
  "willingness_to_pay": {
    "median_usd": number,
    "distribution": {"under_10": number, "10_to_50": number, "50_to_100": number, "over_100": number}
  },
  "key_findings": ["string"],
  "segment_breakdown": [{"segment": "string", "percentage": number, "insight": "string"}],
  "recommendation": "proceed|pivot|stop",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Analyze these survey responses for the concept:\n{concept}\n"
            f"Responses: {responses}\n\nSummarize demand signals, willingness to pay, "
            "and give a clear proceed/pivot/stop recommendation."
        )
        return await self._structured_output(prompt, schema)
