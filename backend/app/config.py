"""
app/config.py
─────────────
Application configuration loaded from environment variables via pydantic-settings.
Falls back to .env file for local development.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/engagement_drift"

    # Application
    secret_key: str = "dev-secret-key"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    # Drift thresholds (percentage drop)
    declining_threshold: float = 30.0   # >= 30% drop → Declining
    at_risk_threshold: float = 60.0     # >= 60% drop → At-Risk


settings = Settings()
