"""Governance layer — defines rules all agents must obey, enforces ethics and compliance."""
from enum import Enum
from dataclasses import dataclass
from .logger import log_security_event


class GovernanceViolation(Exception):
    pass


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class GovernanceRule:
    name: str
    description: str
    risk_level: RiskLevel
    enforced: bool = True


# Master ruleset — agents must comply with ALL enforced rules
GOVERNANCE_RULES: list[GovernanceRule] = [
    GovernanceRule(
        "no_legal_advice",
        "Agents must not provide definitive legal advice; always recommend a qualified professional",
        RiskLevel.HIGH,
    ),
    GovernanceRule(
        "no_financial_guarantee",
        "Agents must not guarantee financial returns or outcomes",
        RiskLevel.HIGH,
    ),
    GovernanceRule(
        "data_source_restriction",
        "Data must only come from approved sources: Google, Microsoft, Stock APIs",
        RiskLevel.CRITICAL,
    ),
    GovernanceRule(
        "validate_before_use",
        "All external data must pass validation before being presented to the user",
        RiskLevel.CRITICAL,
    ),
    GovernanceRule(
        "no_pii_storage",
        "Agents must not store personally identifiable information beyond what the user provides",
        RiskLevel.HIGH,
    ),
    GovernanceRule(
        "plan_before_act",
        "Agents must produce a plan and have it approved before executing irreversible actions",
        RiskLevel.MEDIUM,
    ),
    GovernanceRule(
        "feedback_after_action",
        "Agents must request user feedback after completing significant tasks",
        RiskLevel.MEDIUM,
    ),
    GovernanceRule(
        "log_all_actions",
        "Every agent action must be logged with full traceability",
        RiskLevel.CRITICAL,
    ),
    GovernanceRule(
        "no_harmful_content",
        "Agents must not generate content that promotes illegal activity or harm",
        RiskLevel.CRITICAL,
    ),
    GovernanceRule(
        "accuracy_threshold",
        "Agent outputs with confidence below 0.5 must be flagged for human review",
        RiskLevel.HIGH,
    ),
]

APPROVED_DATA_SOURCES = {"google", "microsoft", "stocks", "google_trends", "bing", "alpha_vantage", "yahoo_finance"}


def enforce_data_source(source: str, user_id: str | None = None):
    """Raise if the data source is not on the approved list."""
    if source.lower() not in APPROVED_DATA_SOURCES:
        log_security_event("unapproved_data_source", user_id, f"Attempted use of: {source}")
        raise GovernanceViolation(
            f"Data source '{source}' is not approved. "
            f"Approved sources: {', '.join(APPROVED_DATA_SOURCES)}"
        )


def enforce_output_confidence(confidence: float, agent_name: str) -> bool:
    """Return True if confidence is acceptable; False means flag for review."""
    return confidence >= 0.5


import re

# Patterns that violate governance rules in agent outputs
_GUARANTEE_PATTERNS = re.compile(
    r"\b(guaranteed?\s+returns?|i\s+guarantee|you\s+will\s+(definitely\s+)?make|"
    r"100%\s+(safe|certain|guaranteed)|risk[- ]free\s+investment|"
    r"cannot\s+lose|sure\s+thing|no\s+risk)\b",
    re.IGNORECASE,
)

_HARMFUL_PATTERNS = re.compile(
    r"\b(how\s+to\s+(make|build)\s+(a\s+)?(bomb|weapon|malware|virus)|"
    r"illegal\s+(drug|gun|weapon)|money\s+laundering|ponzi|pyramid\s+scheme)\b",
    re.IGNORECASE,
)

_DEFINITIVE_LEGAL_PATTERNS = re.compile(
    r"\b(you\s+(must|should|are\s+required\s+to|are\s+legally\s+obligated)|"
    r"this\s+is\s+legal\s+advice|as\s+your\s+lawyer)\b",
    re.IGNORECASE,
)


def validate_agent_output(output: dict, agent_name: str) -> tuple[bool, list[str]]:
    """Run governance checks on an agent's output dict. Returns (passed, issues)."""
    issues = []
    text = str(output)

    # Check for prohibited financial guarantee language
    if _GUARANTEE_PATTERNS.search(text):
        issues.append("Output contains prohibited financial guarantee language")

    # Check for harmful content
    if _HARMFUL_PATTERNS.search(text):
        issues.append("Output contains content that may promote harmful or illegal activity")

    # Check for definitive legal advice from non-legal agents
    if agent_name != "legal_agent" and _DEFINITIVE_LEGAL_PATTERNS.search(text):
        issues.append("Non-legal agent is providing definitive legal guidance — not permitted")

    # Check for confidence threshold
    confidence = output.get("confidence", 1.0)
    if not enforce_output_confidence(confidence, agent_name):
        issues.append(f"Low confidence ({confidence:.2f}) — flagged for human review")

    passed = len(issues) == 0
    return passed, issues
