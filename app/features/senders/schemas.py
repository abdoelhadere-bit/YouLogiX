from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class SenderInput(BaseModel):
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    phone: str = Field(min_length=5, max_length=30)
    address: str = Field(min_length=1)


class SenderRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    address: str
    created_at: datetime


class SenderPage(BaseModel):
    items: list[SenderRead]
    total: int
    page: int
    page_size: int
