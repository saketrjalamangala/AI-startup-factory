"""
Prototype Feedback Agent
Structures prototype feedback sessions, analyzes usability data,
and generates prioritized improvement recommendations.
"""
from .base_agent import BaseAgent
from backend.core.config import settings


class PrototypeFeedbackAgent(BaseAgent):
    name = "prototype_feedback_agent"
    description = "Collects and analyzes prototype feedback to guide product decisions"
    model = settings.openai_fast_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        concept = inputs.get("concept", {})
        product = inputs.get("product", {})
        feedback_data = inputs.get("feedback", [])
        mode = inputs.get("mode", "design")

        if mode == "design":
            return await self._design_session(concept, product)
        return await self._analyze_feedback(concept, feedback_data)

    async def _design_session(self, concept: dict, product: dict) -> dict:
        schema = """{
  "session_guide": {
    "duration_minutes": number,
    "participant_criteria": ["string"],
    "tasks": [
      {"task_number": number, "instruction": "string", "success_criteria": "string", "time_limit_minutes": number}
    ],
    "observation_checklist": ["string"],
    "post_session_questions": ["string"]
  },
  "tools_needed": ["string"],
  "participant_count": number,
  "remote_or_in_person": "remote|in-person|both",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Design a prototype feedback session for:\nConcept: {concept}\nProduct: {product}\n\n"
            "Create realistic tasks that mirror actual user workflows. "
            "Define clear success criteria for each task. "
            "Include think-aloud protocol guidance."
        )
        return await self._structured_output(prompt, schema)

    async def _analyze_feedback(self, concept: dict, feedback_data: list) -> dict:
        schema = """{
  "usability_score": number (0-100),
  "task_completion_rates": [{"task": "string", "completion_percent": number}],
  "top_usability_issues": [
    {"issue": "string", "severity": "critical|high|medium|low", "frequency": number, "fix": "string"}
  ],
  "positive_signals": ["string"],
  "prioritized_improvements": [
    {"improvement": "string", "effort": "low|medium|high", "impact": "low|medium|high", "priority": number}
  ],
  "product_market_fit_signal": "strong|moderate|weak|none",
  "overall_recommendation": "string",
  "confidence": number (0.0-1.0)
}"""
        prompt = (
            f"Analyze prototype feedback for:\n{concept}\nFeedback data: {feedback_data}\n\n"
            "Score usability. Identify critical issues. Prioritize improvements by effort/impact. "
            "Signal product-market fit strength."
        )
        return await self._structured_output(prompt, schema)
