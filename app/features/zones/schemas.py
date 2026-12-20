from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


ZoneName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
]
PostalCode = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=16),
]


class ZoneCreate(BaseModel):
    name: ZoneName
    postal_code: PostalCode


class ZoneUpdate(BaseModel):
    name: ZoneName
    postal_code: PostalCode


class ZoneRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    postal_code: str
    created_at: datetime


class ZonePage(BaseModel):
    items: list[ZoneRead]
    total: int
    page: int
    page_size: int
