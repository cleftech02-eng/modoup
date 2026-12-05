import ipaddress
import logging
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
    # Optional email delivery. Brevo is the preferred provider; Resend remains
    # available for rollback when EMAIL_PROVIDER=resend. When the selected
    # provider is not configured, email stays disabled and auth remains
    # recovery-code only.
    BREVO_API_KEY: str = ""
    BREVO_WEBHOOK_SECRET: str = ""
    RESEND_API_KEY: str = ""
    MAIL_FROM: str = ""
    MAIL_FROM_NAME: str = "Modo Up"
    EMAIL_PROVIDER: str = ""
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    FORWARDED_ALLOW_IPS: str = ""
    CLOUDFLARE_ORIGIN_SECRET: str = ""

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


logger = logging.getLogger(__name__)


def check_proxy_configuration(settings=None) -> None:
    """Log production trusted-proxy configuration status.

    This function only performs syntactic checks and review prompts. It cannot
    prove that a CIDR range belongs to Render or Cloudflare.
    """

    current = settings if settings is not None else get_settings()
    environment = str(current.ENVIRONMENT or "").strip().lower()
    is_production = environment in {"production", "prod"}

    if not is_production:
        logger.info("PROXY_CONFIG_DEV: trusted proxy checks skipped in development")
        return

    forwarded = str(current.FORWARDED_ALLOW_IPS or "").strip()

    if not forwarded:
        logger.warning(
            "PROXY_CONFIG_MISSING: FORWARDED_ALLOW_IPS is not configured in production"
        )
        return

    if forwarded == "*":
        logger.critical(
            "PROXY_CONFIG_WILDCARD_UNSAFE: wildcard trusted proxy configuration is unsafe"
        )
        return

    values = [value.strip() for value in forwarded.split(",") if value.strip()]

    if values and all(value in {"127.0.0.1", "::1"} for value in values):
        logger.warning(
            "PROXY_CONFIG_LOOPBACK_ONLY: trusted proxy configuration is loopback-only in production"
        )
        return

    invalid_count = 0
    for value in values:
        candidate = value
        try:
            if "/" in candidate:
                ipaddress.ip_network(candidate, strict=False)
            else:
                ipaddress.ip_address(candidate)
        except ValueError:
            invalid_count += 1

    if invalid_count:
        logger.warning(
            "PROXY_CONFIG_REVIEW_REQUIRED: %s syntactically invalid trusted proxy entr%s",
            invalid_count,
            "y" if invalid_count == 1 else "ies",
        )
        return

    logger.warning(
        "PROXY_CONFIG_REVIEW_REQUIRED: trusted proxy configuration is present but not infrastructure-verified"
    )
