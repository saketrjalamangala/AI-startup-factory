from .auth import router as auth_router
from .opportunities import router as opportunities_router
from .startups import router as startups_router
from .dashboard import router as dashboard_router
from .agents import router as agents_router
from .feedback import router as feedback_router
from .user import router as user_router

__all__ = [
    "auth_router",
    "opportunities_router",
    "startups_router",
    "dashboard_router",
    "agents_router",
    "feedback_router",
    "user_router",
]
