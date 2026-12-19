from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.zones import service
from app.features.zones.schemas import ZoneCreate, ZoneRead


router = APIRouter(prefix="/zones", tags=["zones"])


@router.get("", response_model=list[ZoneRead])
def get_zones(db: Session = Depends(get_db)) -> list[ZoneRead]:
    return service.list_zones(db)


@router.post("", response_model=ZoneRead, status_code=status.HTTP_201_CREATED)
def create_zone(
    data: ZoneCreate,
    db: Session = Depends(get_db),
) -> ZoneRead:
    try:
        return service.create_zone(db, data)
    except service.ZoneAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A delivery zone with that name or postal code already exists.",
        ) from error
