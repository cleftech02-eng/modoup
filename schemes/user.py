from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

USERNAME_PATTERN = r"^[A-Za-z0-9_.-]+$"


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    # Username is preserved where supplied, but is no longer required during
    # normal registration; the backend derives one from the email address.
    username: str | None = Field(default=None, min_length=3, max_length=32, pattern=USERNAME_PATTERN)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    confirm_password: str | None = Field(default=None, min_length=8, max_length=72)

    @field_validator("confirm_password")
    @classmethod
    def _passwords_match(cls, value, info):
        if value is not None and info.data.get("password") is not None and value != info.data.get("password"):
            raise ValueError("Passwords do not match")
        return value

    @field_validator("email", mode="before")
    @classmethod
    def _normalize_email(cls, value):
        if value is None:
            return value

        value = str(value).strip()

        if not value:
            raise ValueError("Email is required")

        return value


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    username: str | None = None
    email: EmailStr | None = None
    avatar: str | None = None
    current_realm_id: int | None = None
    selected_track_id: int | None = None
    hp: int
    level: int
    is_verified: bool = False
    is_admin: bool = False
    has_email: bool = False
    has_recovery_code: bool = False


class SignupOut(UserOut):
    """Signup response.

    ``recovery_code`` carries the plaintext exactly once, and only for accounts
    created without an email address. It is never returned again.
    """

    recovery_code: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
