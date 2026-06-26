"""
Execution Coach Agent
Transforms strategy into daily actionable tasks.
Generates today's mission, weekly sprints, and auto-updates as tasks complete.
"""
from .base_agent import BaseAgent
from backend.core.config import settings
from datetime import datetime, timezone


class ExecutionCoachAgent(BaseAgent):
    name = "execution_coach"
    description = "Converts strategy into daily missions and actionable sprint plans"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        startup = inputs.get("startup", {})
        build_progress = inputs.get("build_progress", {})
        completed_tasks = inputs.get("completed_tasks", [])
        priorities = inputs.get("priorities", [])
        today = datetime.now(timezone.utc).strftime("%A, %B %d, %Y")

        schema = """{
  "todays_mission": {
    "date": "string",
    "primary_goal": "string",
    "tasks": [
      {
        "id": "string",
        "title": "string",
        "description": "string",
        "estimated_hours": number,
        "category": "product|marketing|sales|legal|finance|operations",
        "priority": "critical|high|medium|low",
        "resources_needed": ["string"]
      }
    ],
    "focus_tip": "string"
  },
  "weekly_sprint": {
    "week_theme": "string",
    "days": [
      {"day": "string", "focus": "string", "key_task": "string"}
    ]
  },
  "30_day_plan": [
    {"week": number, "goal": "string", "milestones": ["string"]}
  ],
  "blockers_to_resolve": ["string"],
  "quick_wins": ["string (tasks doable in under 2 hours)"],
  "next_milestone": {
    "title": "string",
    "target_date": "string",
    "tasks_remaining": number
  },
  "motivational_insight": "string",
  "confidence": number (0.0-1.0)
}"""

        prompt = (
            f"Today is {today}. Act as an experienced startup execution coach.\n"
            f"Startup context: {startup}\n"
            f"Build progress: {build_progress}\n"
            f"Completed tasks: {completed_tasks}\n"
            f"Current priorities: {priorities}\n\n"
            "Generate today's specific, actionable mission. "
            "Create a realistic weekly sprint plan. Outline a 30-day plan. "
            "Identify blockers. Highlight quick wins. "
            "Every task must be specific, measurable, and achievable today."
        )

        return await self._structured_output(prompt, schema, user_id)
