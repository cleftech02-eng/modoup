from functools import lru_cache
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
ENV_FILE = Path(__file__).resolve().parent / ".env"
DEV_ORIGINS = (
    "http://localhost:5176",
    "http://127.0.0.1:5176",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://modoup.vercel.app",
    "https://modoup-frontend.vercel.app",
)
class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    BASE_URL: str = "https://modoup-1.onrender.com"

    CORS_ORIGINS: str = "https://modoup.vercel.app,"\
    "https://modoup-frontend.vercel.app,"\
    "http://localhost:5176,http://127.0.0.1:5176"
    CORS_ORIGIN_REGEX: str = ""
    TEST_DATABASE_URL: str = ""
    FRONTEND_URL: str = "https://modoup.vercel.app"
    MAIL_SERVER: str = "smtp.gmail.com"
    MAIL_PORT: int = 587
    MAIL_USERNAME: str = ""
    MAIL_PASSWORD: str = ""
    MAIL_FROM: str = ""
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str

    @property
    def cors_origin_regex(self) -> str | None:
        """Optional pattern for origins that change, such as Vercel previews."""

        pattern = self.CORS_ORIGIN_REGEX.strip()

        return pattern or None

    @property
    def cors_origins(self) -> list[str]:
        origins = [
            origin.strip().rstrip("/")
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

        for origin in DEV_ORIGINS:
            if origin not in origins:
                origins.append(origin)

        return origins

    @field_validator("*", mode="before")
    @classmethod
    def _strip_string_values(cls, value):
        """Trim accidental whitespace/quotes from configuration values.

        Render and local ``.env`` files frequently carry trailing spaces or
        surrounding quotes. Trimming keeps creation and validation of tokens
        using the same clean value without changing intentional content.
        """

        if not isinstance(value, str):
            return value

        value = value.strip()

        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1].strip()

        return value

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
