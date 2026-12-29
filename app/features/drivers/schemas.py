from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class DriverInput(BaseModel):
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    phone: str = Field(min_length=5, max_length=30)
    vehicle: str = Field(min_length=1, max_length=100)
    assigned_zone_id: int = Field(gt=0)


class DriverCreate(DriverInput):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class DriverRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    phone: str
    vehicle: str
    assigned_zone_id: int
    created_at: datetime


class DriverPage(BaseModel):
    items: list[DriverRead]
    total: int
    page: int
    page_size: int
