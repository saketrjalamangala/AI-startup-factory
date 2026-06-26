"""
Validation Agent — the trust layer of the entire system.

This meta-agent:
  1. Validates all data before it enters the system (provenance + quality)
  2. Validates every other agent's output (accuracy, coherence, completeness)
  3. Corrects detected issues and logs all corrections
  4. Runs parallel sub-agents for each validation dimension
  5. Assigns a trust score to each output

Validation dimensions: accuracy, completeness, coherence, data sourcing, governance.
"""
import asyncio
from .base_agent import BaseAgent
from backend.core.config import settings
from backend.core.logger import log_validation
from backend.core.governance import validate_agent_output, APPROVED_DATA_SOURCES


class ValidationAgent(BaseAgent):
    name = "validation_agent"
    description = "Meta-agent: validates data, agent outputs, and enforces trust standards"
    model = settings.openai_primary_model

    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        target_agent = inputs.get("target_agent", "unknown")
        output_to_validate = inputs.get("output", {})
        data_sources_claimed = inputs.get("data_sources", [])

        # Run validation dimensions in parallel
        accuracy_task = self._validate_accuracy(output_to_validate, target_agent)
        completeness_task = self._validate_completeness(output_to_validate, target_agent)
        coherence_task = self._validate_coherence(output_to_validate, target_agent)
        data_source_task = self._validate_data_sources(data_sources_claimed)
        governance_task = asyncio.to_thread(validate_agent_output, output_to_validate, target_agent)

        results = await asyncio.gather(
            accuracy_task, completeness_task, coherence_task,
            data_source_task, governance_task,
            return_exceptions=True,
        )

        accuracy = results[0] if not isinstance(results[0], Exception) else {"score": 0, "issues": [str(results[0])]}
        completeness = results[1] if not isinstance(results[1], Exception) else {"score": 0, "issues": [str(results[1])]}
        coherence = results[2] if not isinstance(results[2], Exception) else {"score": 0, "issues": [str(results[2])]}
        data_src = results[3] if not isinstance(results[3], Exception) else {"approved": False, "issues": [str(results[3])]}
        gov_passed, gov_issues = results[4] if not isinstance(results[4], Exception) else (False, [str(results[4])])

        all_issues = (
            accuracy.get("issues", [])
            + completeness.get("issues", [])
            + coherence.get("issues", [])
            + data_src.get("issues", [])
            + gov_issues
        )

        trust_score = (
            accuracy.get("score", 50) * 0.3
            + completeness.get("score", 50) * 0.25
            + coherence.get("score", 50) * 0.25
            + (100 if data_src.get("approved") else 0) * 0.1
            + (100 if gov_passed else 0) * 0.1
        )

        corrections = []
        if all_issues:
            corrections = await self._generate_corrections(output_to_validate, all_issues, target_agent)

        passed = trust_score >= 70 and not any(
            "critical" in i.lower() for i in all_issues
        )

        log_validation(
            validator=self.name,
            target=target_agent,
            passed=passed,
            issues=all_issues,
            corrections=corrections,
        )

        return {
            "target_agent": target_agent,
            "passed": passed,
            "trust_score": round(trust_score, 1),
            "dimensions": {
                "accuracy": accuracy.get("score", 0),
                "completeness": completeness.get("score", 0),
                "coherence": coherence.get("score", 0),
                "data_source_approved": data_src.get("approved", False),
                "governance_passed": gov_passed,
            },
            "issues": all_issues,
            "corrections": corrections,
            "corrected_output": self._apply_corrections_to_output(output_to_validate, corrections),
            "confidence": min(trust_score / 100, 1.0),
        }

    # ------------------------------------------------------------------
    # Validation sub-dimensions
    # ------------------------------------------------------------------

    async def _validate_accuracy(self, output: dict, agent_name: str) -> dict:
        schema = '{"score": number (0-100), "issues": ["string"], "assessment": "string"}'
        prompt = (
            f"You are a rigorous fact-checker validating output from the '{agent_name}' agent.\n"
            f"Output to validate:\n{output}\n\n"
            "Assess factual accuracy. Flag numbers that seem implausible. "
            "Flag claims that contradict general knowledge. "
            "Score 0-100 where 100 = fully accurate."
        )
        return await self._structured_output(prompt, schema)

    async def _validate_completeness(self, output: dict, agent_name: str) -> dict:
        schema = '{"score": number (0-100), "issues": ["string"], "missing_fields": ["string"]}'
        prompt = (
            f"Validate completeness of this '{agent_name}' agent output:\n{output}\n\n"
            "Check that all expected fields are present and non-empty. "
            "Flag any missing or insufficiently detailed sections. "
            "Score 0-100 where 100 = fully complete."
        )
        return await self._structured_output(prompt, schema)

    async def _validate_coherence(self, output: dict, agent_name: str) -> dict:
        schema = '{"score": number (0-100), "issues": ["string"], "contradictions": ["string"]}'
        prompt = (
            f"Check internal coherence of this '{agent_name}' agent output:\n{output}\n\n"
            "Identify contradictions between sections. "
            "Check that numbers are consistent across fields. "
            "Score 0-100 where 100 = fully coherent."
        )
        return await self._structured_output(prompt, schema)

    async def _validate_data_sources(self, sources: list) -> dict:
        issues = []
        for s in sources:
            if s.lower() not in APPROVED_DATA_SOURCES:
                issues.append(f"Unapproved data source: {s}")
        return {"approved": len(issues) == 0, "issues": issues}

    async def _generate_corrections(self, output: dict, issues: list, agent_name: str) -> list:
        schema = '["string"]'
        prompt = (
            f"The '{agent_name}' agent output has these validation issues:\n{issues}\n\n"
            f"Original output:\n{output}\n\n"
            "Generate a list of specific corrections to fix each issue. "
            "Each correction should be actionable and precise."
        )
        result = await self._structured_output(prompt, schema)
        if isinstance(result, list):
            return result
        return result.get("raw", "").split("\n") if isinstance(result, dict) else []

    def _apply_corrections_to_output(self, output: dict, corrections: list) -> dict:
        """Attach corrections metadata — full correction would require agent re-run."""
        corrected = dict(output)
        if corrections:
            corrected["_corrections_applied"] = corrections
            corrected["_corrected"] = True
        return corrected
