from pydantic import BaseModel, ConfigDict, EmailStr, Field
class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: EmailStr
    avatar: str | None = None
    current_realm_id: int | None = None
    selected_track_id: int | None = None
    hp: int
    level: int
    is_verified: bool = False
    is_admin: bool = False


class SignupOut(UserOut):
    """Signup response: the new account plus whether mail actually left."""

    email_sent: bool = False

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
