from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.features.auth.dependencies import get_current_user, require_roles
from app.features.auth.model import Role, User

from app.core.database import get_db
from app.features.parcels import service
from app.features.parcels.model import ParcelPriority, ParcelStatus
from app.features.parcels.schemas import (
    DriverAssignment,
    ParcelCreate,
    ParcelHistoryPage,
    ParcelPage,
    ParcelRead,
    ParcelSortField,
    ParcelStatusUpdate,
    ParcelUpdate,
)


router = APIRouter(prefix="/parcels", tags=["parcels"])


@router.get("", response_model=ParcelPage)
def get_parcels(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: ParcelSortField = "created_at",
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    status: ParcelStatus | None = None,
    zone_id: int | None = Query(default=None, gt=0),
    priority: ParcelPriority | None = None,
    city: str | None = Query(default=None, min_length=1, max_length=120),
    sender_id: int | None = Query(default=None, gt=0),
    recipient_id: int | None = Query(default=None, gt=0),
    driver_id: int | None = Query(default=None, gt=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ParcelPage:
    return service.list_parcels(
        db,
        current_user=current_user,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        status=status,
        zone_id=zone_id,
        priority=priority.value if priority else None,
        city=city,
        sender_id=sender_id,
        recipient_id=recipient_id,
        driver_id=driver_id,
    )


@router.get(
    "/{parcel_id}",
    response_model=ParcelRead,
)
def get_parcel(
    parcel_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ParcelRead:
    return service.get_parcel(db, parcel_id, current_user)


@router.post(
    "",
    response_model=ParcelRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_roles(Role.GESTIONNAIRE, Role.CLIENT_EXPEDITEUR))
    ],
)
def create_parcel(
    data: ParcelCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ParcelRead:
    return service.create_parcel(db, data, current_user)


@router.put(
    "/{parcel_id}",
    response_model=ParcelRead,
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)
def update_parcel(
    parcel_id: int, data: ParcelUpdate, db: Session = Depends(get_db)
) -> ParcelRead:
    return service.update_parcel(db, parcel_id, data)


@router.delete(
    "/{parcel_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)
def delete_parcel(parcel_id: int, db: Session = Depends(get_db)) -> Response:
    service.delete_parcel(db, parcel_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch(
    "/{parcel_id}/status",
    response_model=ParcelRead,
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE, Role.LIVREUR))],
)
def update_parcel_status(
    parcel_id: int,
    data: ParcelStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ParcelRead:
    return service.change_status(db, parcel_id, data, current_user)
@router.put(
    "/{parcel_id}/driver",
    response_model=ParcelRead,
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)
def assign_driver(
    parcel_id: int,
    data: DriverAssignment,
    db: Session = Depends(get_db),
) -> ParcelRead:
    return service.assign_driver(db, parcel_id, data)


@router.get(
    "/{parcel_id}/history",
    response_model=ParcelHistoryPage,
)
def get_parcel_history(
    parcel_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ParcelHistoryPage:
    return service.get_status_history(
        db,
        parcel_id=parcel_id,
        page=page,
        page_size=page_size,
        current_user=current_user,
    )
