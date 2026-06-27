"""
AI Startup Factory — Main FastAPI Application
The world's first autonomous startup incubator.
"""
import time
from collections import defaultdict
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from backend.core.database import init_db
from backend.core.logger import app_logger, log_security_event
from backend.core.governance import GovernanceViolation
from backend.core.config import settings
from backend.routes import (
    auth_router,
    opportunities_router,
    startups_router,
    dashboard_router,
    agents_router,
    feedback_router,
    user_router,
)

# Simple in-memory rate limiter (use Redis in production for multi-process)
_rate_limit_store: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_REQUESTS = 60   # requests per window
RATE_LIMIT_WINDOW = 60.0   # seconds
AUTH_RATE_LIMIT = 10       # stricter limit for auth endpoints


@asynccontextmanager
async def lifespan(app: FastAPI):
    app_logger.info("AI Startup Factory starting up...")
    await init_db()
    app_logger.info("Database initialized.")
    yield
    app_logger.info("AI Startup Factory shutting down.")


app = FastAPI(
    title="AI Startup Factory",
    description="The world's first autonomous startup incubator — discovers, validates, and helps launch startups.",
    version="1.0.0",
    lifespan=lifespan,
)

import os

_VERCEL_URL = os.environ.get("VERCEL_FRONTEND_URL", "")
_FRONTEND_URL = os.environ.get("FRONTEND_URL", "")  # GitHub Pages or any deployed frontend
_LOCAL_ORIGINS = ["http://localhost:3000", "http://localhost:5173", "http://localhost:5174"]
ALLOWED_ORIGINS = _LOCAL_ORIGINS + [u for u in [_VERCEL_URL, _FRONTEND_URL] if u]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    """Add security headers to every response."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    if settings.app_env != "development":
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
    return response


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Simple IP-based rate limiter. Auth endpoints get a tighter limit."""
    client_ip = request.client.host if request.client else "unknown"
    path = request.url.path
    now = time.time()

    is_auth = path.startswith("/auth/")
    limit = AUTH_RATE_LIMIT if is_auth else RATE_LIMIT_REQUESTS
    key = f"{client_ip}:{'auth' if is_auth else 'api'}"

    # Prune old entries
    _rate_limit_store[key] = [t for t in _rate_limit_store[key] if now - t < RATE_LIMIT_WINDOW]

    if len(_rate_limit_store[key]) >= limit:
        log_security_event("rate_limit_exceeded", None, f"IP={client_ip} path={path}")
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"error": "rate_limit", "detail": "Too many requests. Please slow down."},
            headers={"Retry-After": str(int(RATE_LIMIT_WINDOW))},
        )

    _rate_limit_store[key].append(now)
    return await call_next(request)


# --- Exception handlers ---

@app.exception_handler(GovernanceViolation)
async def governance_handler(request: Request, exc: GovernanceViolation):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "governance_violation", "detail": str(exc)},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "validation_error", "detail": exc.errors()},
    )


@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    app_logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "internal_error", "detail": "An unexpected error occurred."},
    )


# --- Routes ---
app.include_router(auth_router)
app.include_router(opportunities_router)
app.include_router(startups_router)
app.include_router(dashboard_router)
app.include_router(agents_router)
app.include_router(feedback_router)
app.include_router(user_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "AI Startup Factory"}


@app.get("/")
async def root():
    return {
        "service": "AI Startup Factory API",
        "version": "1.0.0",
        "docs": "/docs",
        "description": "The world's first autonomous startup incubator",
    }
