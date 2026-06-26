from pydantic_settings import BaseSettings
import secrets
import sys


_WEAK_KEYS = {
    "changeme-in-production-use-strong-random-key",
    "changeme",
    "secret",
    "password",
    "",
}


class Settings(BaseSettings):
    # AI Models
    openai_api_key: str = ""
    openai_primary_model: str = "gpt-4o"
    openai_fast_model: str = "gpt-4o-mini"
    openai_reasoning_model: str = "gpt-4o"

    # Data Sources
    serpapi_key: str = ""
    alpha_vantage_key: str = ""

    # Microsoft Graph / Bing
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    microsoft_tenant_id: str = ""

    # App
    database_url: str = "sqlite+aiosqlite:///./startup_factory.db"
    secret_key: str = "changeme-in-production-use-strong-random-key"
    app_env: str = "development"
    log_level: str = "INFO"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Agent Concurrency
    max_concurrent_agents: int = 100
    agent_timeout_seconds: int = 120

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "ignore"}

    @property
    def demo_mode(self) -> bool:
        """True when no real OpenAI API key is configured."""
        return not self.openai_api_key or self.openai_api_key.startswith("your_")

    def __init__(self, **data):
        super().__init__(**data)
        # Refuse to start in production with a weak secret key
        if self.app_env == "production" and self.secret_key in _WEAK_KEYS:
            print(
                "FATAL: SECRET_KEY is not set or uses the default value. "
                "Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\"\n"
                "Set it in .env before running in production.",
                file=sys.stderr,
            )
            sys.exit(1)
        if self.app_env == "development" and self.secret_key in _WEAK_KEYS:
            print(
                "WARNING: Using default SECRET_KEY. "
                "Set a strong SECRET_KEY in .env before going to production.",
                file=sys.stderr,
            )


settings = Settings()
