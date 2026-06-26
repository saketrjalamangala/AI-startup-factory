"""Security: JWT auth, input sanitization, rate limiting, and governance enforcement."""
import re
import secrets
import bcrypt as _bcrypt
from datetime import datetime, timedelta, timezone
from typing import Any
from jose import JWTError, jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .config import settings
from .logger import log_security_event

security_scheme = HTTPBearer()

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours
MIN_PASSWORD_LENGTH = 8
MAX_INPUT_LENGTH = 5000

# Prompt injection + XSS + SQL injection + path traversal patterns
_INJECTION_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"ignore\s+all\s+instructions",
    r"system\s+prompt",
    r"new\s+instructions?",
    r"jailbreak",
    r"act\s+as\s+(a\s+)?(?:different|new|evil|uncensored)",
    r"pretend\s+(you\s+are|to\s+be)",
    r"roleplay\s+as",
    r"you\s+are\s+now\s+(called|named|an?)",
    r"DAN\s+mode",
    r"<script[\s>]",
    r"</script>",
    r"javascript\s*:",
    r"on(load|click|error|mouseover)\s*=",
    r"eval\s*\(",
    r"exec\s*\(",
    r"__import__\s*\(",
    r"subprocess\.",
    r"os\.system",
    r"DROP\s+TABLE",
    r"DELETE\s+FROM",
    r"INSERT\s+INTO.*SELECT",
    r"UNION\s+(ALL\s+)?SELECT",
    r"SELECT\s+\*\s+FROM",
    r"1\s*=\s*1",                # SQLi tautology
    r"\.\./\.\.",                # path traversal
    r"file://",                  # SSRF via file scheme
    r"\x00",                     # null byte injection
]
_INJECTION_RE = re.compile("|".join(_INJECTION_PATTERNS), re.IGNORECASE)


def validate_password_strength(password: str) -> None:
    """Enforce minimum password requirements. Raise HTTPException if weak."""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password must be at least {MIN_PASSWORD_LENGTH} characters",
        )
    if not any(c.isdigit() for c in password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one number",
        )


def hash_password(password: str) -> str:
    validate_password_strength(password)
    salt = _bcrypt.gensalt(rounds=12)
    return _bcrypt.hashpw(password.encode(), salt).decode()


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _bcrypt.checkpw(plain.encode(), hashed.encode())
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.secret_key, algorithm=ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
) -> dict:
    payload = decode_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        log_security_event("invalid_token", None, "Token missing sub claim")
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"user_id": user_id, "email": payload.get("email"), "plan": payload.get("plan", "free")}


def sanitize_input(text: str, user_id: str | None = None) -> str:
    """Strip injection attempts and dangerous content from user input."""
    if _INJECTION_RE.search(text):
        log_security_event("injection_attempt", user_id, f"Input flagged: {text[:100]}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Input contains disallowed content",
        )
    # Strip HTML tags
    clean = re.sub(r"<[^>]+>", "", text)
    # Limit length
    return clean[:5000].strip()


def check_plan_access(user: dict, required_plan: str):
    """Enforce feature gating by subscription plan."""
    plan_order = {"free": 0, "pro": 1, "enterprise": 2}
    user_level = plan_order.get(user.get("plan", "free"), 0)
    required_level = plan_order.get(required_plan, 0)
    if user_level < required_level:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"This feature requires a {required_plan} plan",
        )
