from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    environment: Literal["local", "demo", "production"] = Field(
        default="demo",
        description="Controls data connectors and feature flags",
    )
    orchestrator_timezone: str = Field(default="UTC", description="Used for SLA calculations")
    planner_max_parallelism: int = Field(default=4)
    evidence_root: Path = Field(default_factory=lambda: Path("./.artifacts"))
    ai_provider: Literal["none", "gemini"] = "gemini"
    gemini_model: str = "gemini-1.5-flash"
    gemini_api_key: str | None = Field(default=None, description="Google Generative AI API key")
    feature_variance_simulator: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
