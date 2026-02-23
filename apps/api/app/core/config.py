from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Clawcraft API"
    app_env: str = "development"
    app_port: int = 8000
    database_url: str = "postgresql+psycopg://clawcraft:clawcraft@localhost:5432/clawcraft"
    redis_url: str = "redis://localhost:6379/0"
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    default_budget_cap_usd: float = 150.0
    default_claw_dir: str = "../../claws"
    jwt_secret: str = "change-me"
    enable_metrics: bool = True
    clawbot_image: str = "ghcr.io/openclaw/clawbot:latest"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def claw_dir_path(self) -> Path:
        base = Path(__file__).resolve().parents[3]
        return (base / self.default_claw_dir).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
