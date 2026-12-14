from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "MINDTRACE"
    APP_VERSION: str = "1.0.0"
    MINDTRACE_ENV: str = "development"
    AUTH_MODE: str = "demo"  # "demo" (local fallback allowed) | "strict" (JWT required)
    MINDTRACE_SECRET_KEY: str = "mindtrace-local-dev-secret-key-not-for-production"
    MINDTRACE_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 240
    AUTH_RATE_LIMIT_PER_MINUTE: int = 30
    TRUSTED_PROXY_HOSTS: str = "127.0.0.1,::1"
    REDIS_URL: str = ""

    DATABASE_URL: str = "sqlite:///./mindtrace_dev.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    DEFAULT_RANDOM_SEED: int = 42
    MAX_SIMULATION_STEPS: int = 50
    WORKING_MEMORY_CAPACITY: int = 7
    ENABLE_EXTERNAL_LLM: bool = False

    @property
    def is_strict_auth(self) -> bool:
        return self.MINDTRACE_ENV.lower() == "production" or self.AUTH_MODE.lower() == "strict"

    @property
    def trusted_proxies_list(self) -> List[str]:
        return [p.strip() for p in self.TRUSTED_PROXY_HOSTS.split(",") if p.strip()]

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
