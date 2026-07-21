"""Base application settings shared by every service.

Each service defines its own `Settings(BaseAppSettings)` subclass adding service-specific fields
(e.g. Auth Service adds `jwt_private_key_path`). Nothing service-specific belongs here.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    DEV = "dev"
    STAGING = "staging"
    PROD = "prod"


class BaseAppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    service_name: str = Field(..., description="Stable service identifier, e.g. 'doctor-service'.")
    environment: Environment = Environment.LOCAL
    log_level: str = "INFO"
    log_json: bool = True

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/postgres",
        description="Async SQLAlchemy DSN for this service's own database.",
    )
    redis_url: str = "redis://localhost:6379/0"
    kafka_bootstrap_servers: str = "localhost:9092"

    otel_exporter_otlp_endpoint: str = "http://localhost:4317"
    otel_traces_enabled: bool = True
    prometheus_metrics_enabled: bool = True

    cors_allow_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    request_timeout_seconds: float = 30.0

    auth_jwks_url: str = Field(
        default="http://auth-service:8000/.well-known/jwks.json",
        description="Where downstream services fetch Auth Service's public keys to verify JWTs.",
    )

    llm_provider: str = Field(
        default="ollama", description="ollama | openai | gemini | azure_openai"
    )
    llm_model: str = "llama3.2:3b"
    ollama_base_url: str = "http://ollama:11434"
    openai_api_key: str | None = None
    openai_model: str | None = None
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    azure_openai_api_key: str | None = None
    azure_openai_endpoint: str | None = None
    azure_openai_deployment: str | None = None
    huggingface_api_token: str | None = None

    embedding_provider: str = Field(
        default="ollama",
        description="ollama | openai | gemini | sentence_transformers | huggingface",
    )
    embedding_model: str = "nomic-embed-text"

    @property
    def is_local(self) -> bool:
        return self.environment == Environment.LOCAL


# Each service defines its own cached loader against its own Settings subclass, e.g.:
#
#     class Settings(BaseAppSettings):
#         jwt_private_key_path: str
#
#     @lru_cache
#     def get_settings() -> Settings:
#         return Settings(service_name="auth-service")
