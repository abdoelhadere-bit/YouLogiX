from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.zones import service
from app.features.zones.schemas import ZoneCreate, ZonePage, ZoneRead, ZoneUpdate

from app.features.auth.model import Role
from app.features.auth.dependencies import require_roles

router = APIRouter(prefix="/zones", tags=["zones"], dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],)


@router.get("", response_model=ZonePage)
def get_zones(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: Literal["name", "postal_code", "created_at"] = "name",
    sort_order: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
) -> ZonePage:
    return service.list_zones(
        db,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get("/{zone_id}", response_model=ZoneRead)
def get_zone(zone_id: int, db: Session = Depends(get_db)) -> ZoneRead:
    return service.get_zone(db, zone_id)


@router.post("", response_model=ZoneRead, status_code=status.HTTP_201_CREATED)
def create_zone(
    data: ZoneCreate,
    db: Session = Depends(get_db),
) -> ZoneRead:
    return service.create_zone(db, data)


@router.put("/{zone_id}", response_model=ZoneRead)
def update_zone(
    zone_id: int,
    data: ZoneUpdate,
    db: Session = Depends(get_db),
) -> ZoneRead:
    return service.update_zone(db, zone_id, data)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, db: Session = Depends(get_db)) -> Response:
    service.delete_zone(db, zone_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
