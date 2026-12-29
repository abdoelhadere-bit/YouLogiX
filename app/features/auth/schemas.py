from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.features.auth.model import Role


class RegisterRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str = Field(min_length=5, max_length=30)
    address: str = Field(min_length=1)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: Role
    is_active: bool
    created_at: datetime