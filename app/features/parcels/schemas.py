from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from app.features.parcels.model import ParcelPriority, ParcelStatus


class ParcelCreate(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    weight: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    priority: ParcelPriority = ParcelPriority.NORMAL
    destination_city: str = Field(min_length=1, max_length=120)
    sender_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)


class ParcelUpdate(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    weight: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    priority: ParcelPriority
    destination_city: str = Field(min_length=1, max_length=120)
    sender_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)


class ParcelRead(BaseModel):
    id: int
    description: str
    weight: Decimal
    status: ParcelStatus
    priority: ParcelPriority
    destination_city: str
    sender_id: int
    recipient_id: int
    zone_id: int
    driver_id: int | None
    created_at: datetime
    updated_at: datetime


class ParcelPage(BaseModel):
    items: list[ParcelRead]
    total: int
    page: int
    page_size: int


class ParcelStatusUpdate(BaseModel):
    status: ParcelStatus


class DriverAssignment(BaseModel):
    driver_id: int = Field(gt=0)


class ParcelHistoryRead(BaseModel):
    id: int
    parcel_id: int
    old_status: ParcelStatus | None
    new_status: ParcelStatus
    driver_id: int | None
    created_at: datetime


class ParcelHistoryPage(BaseModel):
    items: list[ParcelHistoryRead]
    total: int
    page: int
    page_size: int


class PublicParcelStatus(BaseModel):
    status: ParcelStatus
    last_updated_at: datetime
    destination_city: str


ParcelSortField = Literal[
    "created_at", "weight", "status", "priority", "destination_city"
]
