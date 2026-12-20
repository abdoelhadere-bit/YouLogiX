from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class RecipientInput(BaseModel):
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr | None = None
    phone: str = Field(min_length=5, max_length=30)
    address: str = Field(min_length=1)


class RecipientRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr | None
    phone: str
    address: str
    created_at: datetime


class RecipientPage(BaseModel):
    items: list[RecipientRead]
    total: int
    page: int
    page_size: int
