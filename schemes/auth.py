from pydantic import BaseModel, EmailStr
class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str

class GoogleAuthRequest(BaseModel):
    token: str


class ResendVerificationRequest(BaseModel):
    """Address to resend to. The backend answers identically either way."""

    email: EmailStr


class ResendVerificationOut(BaseModel):
    message: str
    sends_used: int
    sends_remaining: int
    retry_after_seconds: int
