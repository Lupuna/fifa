from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    API_KEY: str = "change-me"

    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "recommendations"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/recommendations"
    )
    ALEMBIC_DATABASE_URL: str = Field(
        default="postgresql+psycopg://postgres:postgres@db:5432/recommendations"
    )

    REDIS_URL: str = "redis://redis:6379/0"
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"

    RECOMMENDATIONS_RECOMPUTE_INTERVAL_SECONDS: int = 300
    RECOMMENDATIONS_TOP_N: int = 10

    LOG_LEVEL: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
