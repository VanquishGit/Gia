from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the stateless PCM API."""

    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    cache_ttl_seconds: int = 3600
    cache_max_entries: int = 5
    max_file_size_mb: int = 50
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_prefix="PCM_", env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
