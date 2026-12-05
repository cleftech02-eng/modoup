from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    full_name: str
    username: str
    email: EmailStr | None = None
    password: str


class GoogleAuthRequest(BaseModel):
    token: str


class RecoveryResetRequest(BaseModel):
    """Identify the account, then prove ownership with the recovery code."""

    identifier: str = Field(min_length=1, max_length=150)
    recovery_code: str = Field(min_length=4, max_length=80)
    new_password: str = Field(min_length=8, max_length=72)
    confirm_password: str = Field(min_length=8, max_length=72)


class RecoveryCodeOut(BaseModel):
    """The plaintext code, returned once and never stored."""

    recovery_code: str
    message: str


class RotateRecoveryCodeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)


class EmailRecoveryRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=150)


class EmailRecoveryConfirm(BaseModel):
    token: str = Field(min_length=8, max_length=200)
    new_password: str = Field(min_length=8, max_length=72)
    confirm_password: str = Field(min_length=8, max_length=72)


class AssistedRecoveryRequest(BaseModel):
    """Administrator-initiated recovery. Reason and verification are required."""

    identifier: str = Field(min_length=1, max_length=150)
    reason: str = Field(min_length=5, max_length=500)
    verification_method: str = Field(min_length=3, max_length=64)
    verification_confirmed: bool
    verification_notes: str | None = Field(default=None, max_length=1000)

    @field_validator("verification_confirmed")
    @classmethod
    def _must_be_confirmed(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("Identity verification must be confirmed")
        return True


class AssistedRecoveryOut(BaseModel):
    audit_id: int
    user_id: int
    username: str | None = None
    recovery_code: str
    message: str
