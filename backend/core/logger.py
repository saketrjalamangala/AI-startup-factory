"""Centralized structured logging — every agent action, data fetch, and validation is logged."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from loguru import logger
import sys

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Remove default loguru handler and configure custom ones
logger.remove()

# Console output
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>",
    level="INFO",
    colorize=True,
)

# Persistent file log (all actions)
logger.add(
    LOG_DIR / "startup_factory_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="90 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name} | {message}",
    level="DEBUG",
    encoding="utf-8",
)

# Separate agent actions log (structured JSON)
logger.add(
    LOG_DIR / "agent_actions_{time:YYYY-MM-DD}.jsonl",
    rotation="00:00",
    retention="90 days",
    format="{message}",
    level="INFO",
    filter=lambda r: "AGENT_ACTION" in r["message"],
    encoding="utf-8",
)


def log_agent_action(
    agent_name: str,
    action: str,
    startup_id: str | None = None,
    user_id: str | None = None,
    inputs: dict | None = None,
    outputs: dict | None = None,
    status: str = "success",
    error: str | None = None,
    duration_ms: float | None = None,
) -> str:
    """Log a structured agent action. Returns a unique action_id."""
    action_id = str(uuid.uuid4())
    record = {
        "event": "AGENT_ACTION",
        "action_id": action_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent_name,
        "action": action,
        "startup_id": startup_id,
        "user_id": user_id,
        "status": status,
        "duration_ms": duration_ms,
        "inputs": inputs or {},
        "outputs": outputs or {},
        "error": error,
    }
    logger.info(json.dumps(record))
    return action_id


def log_data_fetch(
    source: str,
    query: str,
    validated: bool,
    record_count: int,
    error: str | None = None,
):
    record = {
        "event": "DATA_FETCH",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "query": query,
        "validated": validated,
        "record_count": record_count,
        "error": error,
    }
    logger.info(f"DATA_FETCH | {json.dumps(record)}")


def log_validation(
    validator: str,
    target: str,
    passed: bool,
    issues: list[str] | None = None,
    corrections: list[str] | None = None,
):
    record = {
        "event": "VALIDATION",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "validator": validator,
        "target": target,
        "passed": passed,
        "issues": issues or [],
        "corrections": corrections or [],
    }
    logger.info(f"VALIDATION | {json.dumps(record)}")


def log_security_event(event_type: str, user_id: str | None, details: str):
    record = {
        "event": "SECURITY",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "user_id": user_id,
        "details": details,
    }
    logger.warning(f"SECURITY | {json.dumps(record)}")


app_logger = logger
