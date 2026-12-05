"""Environment-based application configuration."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), extra="ignore")

    APP_NAME: str = "Clash of Clans AI War Room"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Database: PostgreSQL in production, SQLite fallback for local dev.
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'warroom.db').as_posix()}"

    # Security
    JWT_SECRET_KEY: str = "CHANGE_ME_IN_ENV_dev_only_secret_key_32chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # CORS (comma-separated)
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,http://127.0.0.1:5173"

    # Uploads
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: str = "image/png,image/jpeg,image/webp"

    # Clash of Clans official API (optional)
    COC_API_TOKEN: str = ""
    COC_API_BASE_URL: str = "https://api.clashofclans.com/v1"
    COC_API_TIMEOUT: float = 10.0
    COC_API_MAX_RETRIES: int = 2

    # Pluggable providers: "mock" by default so it runs without paid APIs.
    LLM_PROVIDER: str = "mock"
    VISION_PROVIDER: str = "mock"
    RL_POLICY: str = "rule_based"

    # Optional ChromaDB semantic memory
    CHROMA_ENABLED: bool = False
    CHROMA_PERSIST_DIR: str = str(BASE_DIR / "chroma_data")

    # Agent workflow
    AGENT_MAX_REVISIONS: int = 2
    AGENT_MAX_RETRIES: int = 2

    # Background automation scheduler
    AUTOMATION_ENABLED: bool = False
    AUTOMATION_INTERVAL_SECONDS: int = 300

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def allowed_image_types_list(self) -> list[str]:
        return [t.strip() for t in self.ALLOWED_IMAGE_TYPES.split(",") if t.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
