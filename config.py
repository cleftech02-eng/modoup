
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # JWT Authentication
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # Application
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Public base URL of this API. Used to build links inside emails, so it
    # must point at the deployed origin in production.
    BASE_URL: str = "http://127.0.0.1:8000"

    # Frontend origins allowed to call the API, comma separated.
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Isolated database used by the pytest suite. Never the application database.
    TEST_DATABASE_URL: str = ""

    # Email Verification
    MAIL_SERVER: str = "smtp.gmail.com"
    MAIL_PORT: int = 587
    MAIL_USERNAME: str = ""
    MAIL_PASSWORD: str = ""
    MAIL_FROM: str = ""

    # Google OAuth2
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str

    @property
    def cors_origins(self) -> list[str]:
        """CORS_ORIGINS split into a list of usable origins."""
        return [
            origin.strip().rstrip("/")
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
