from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.auth.dependencies import require_roles
from app.features.auth.model import Role
from app.features.drivers import service
from app.features.drivers.schemas import DriverCreate, DriverInput, DriverPage, DriverRead


router = APIRouter(
    prefix="/drivers",
    tags=["drivers"],
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)


@router.get("", response_model=DriverPage)
def get_drivers(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: Literal["last_name", "created_at"] = "last_name",
    sort_order: Literal["asc", "desc"] = "asc",
    zone_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
) -> DriverPage:
    return service.list_drivers(
        db,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        zone_id=zone_id,
    )


@router.get("/{driver_id}", response_model=DriverRead)
def get_driver(driver_id: int, db: Session = Depends(get_db)) -> DriverRead:
    return service.get_driver(db, driver_id)


@router.post("", response_model=DriverRead, status_code=status.HTTP_201_CREATED)
def create_driver(data: DriverCreate, db: Session = Depends(get_db)) -> DriverRead:
    return service.create_driver(db, data)


@router.put("/{driver_id}", response_model=DriverRead)
def update_driver(
    driver_id: int, data: DriverInput, db: Session = Depends(get_db)
) -> DriverRead:
    return service.update_driver(db, driver_id, data)


@router.delete("/{driver_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_driver(driver_id: int, db: Session = Depends(get_db)) -> Response:
    service.delete_driver(db, driver_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
