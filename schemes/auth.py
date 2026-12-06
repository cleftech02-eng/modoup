from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str
    username: str
    email: EmailStr | None = None
    password: str


class GoogleAuthRequest(BaseModel):
    token: str


class EmailRecoveryRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=150)


class EmailRecoveryConfirm(BaseModel):
    token: str = Field(min_length=8, max_length=200)
    new_password: str = Field(min_length=8, max_length=72)
    confirm_password: str = Field(min_length=8, max_length=72)
