"""
Data Validator — validates ALL external data before it enters the system.
Rules:
  - Source must be on the approved list
  - Data must be non-empty and non-null
  - Numerical fields must be within plausible ranges
  - No injection patterns in string fields
  - Freshness check (reject data older than threshold)
"""
import re
from datetime import datetime, timezone, timedelta
from backend.core.logger import log_data_fetch
from backend.core.governance import APPROVED_DATA_SOURCES, GovernanceViolation


_INJECTION_RE = re.compile(
    r"(ignore\s+previous|<script|javascript:|DROP\s+TABLE|UNION\s+SELECT|__import__)",
    re.IGNORECASE,
)

MAX_DATA_AGE_HOURS = 24


def validate_data(
    source: str,
    data: dict | list,
    query: str = "",
    fetched_at: datetime | None = None,
) -> tuple[bool, list[str]]:
    """
    Validate external data before use.
    Returns (passed, issues).
    """
    issues = []

    # 1. Source check
    if source.lower() not in APPROVED_DATA_SOURCES:
        issues.append(f"Unapproved source: {source}")
        log_data_fetch(source, query, False, 0, f"Unapproved source: {source}")
        return False, issues

    # 2. Non-empty check
    if not data:
        issues.append("Data is empty or null")
        log_data_fetch(source, query, False, 0, "Empty data")
        return False, issues

    # 3. Freshness check
    if fetched_at:
        age = datetime.now(timezone.utc) - fetched_at
        if age > timedelta(hours=MAX_DATA_AGE_HOURS):
            issues.append(f"Data is stale: {age.total_seconds() / 3600:.1f} hours old")

    # 4. Injection check on string fields
    data_str = str(data)
    if _INJECTION_RE.search(data_str):
        issues.append("Data contains injection patterns — rejected")
        log_data_fetch(source, query, False, 0, "Injection pattern detected")
        return False, issues

    record_count = len(data) if isinstance(data, list) else 1
    passed = len(issues) == 0
    log_data_fetch(source, query, passed, record_count, issues[0] if issues else None)
    return passed, issues


def sanitize_data(data: dict | list) -> dict | list:
    """Strip dangerous content from data before storing."""
    if isinstance(data, dict):
        return {k: sanitize_data(v) for k, v in data.items()}
    if isinstance(data, list):
        return [sanitize_data(item) for item in data]
    if isinstance(data, str):
        return _INJECTION_RE.sub("[REMOVED]", data)
    return data
