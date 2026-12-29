from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.parcels import service
from app.features.parcels.schemas import PublicParcelStatus


router = APIRouter(prefix="/public/colis", tags=["public parcel tracking"])


@router.get("/{parcel_id}/statut", response_model=PublicParcelStatus)
def get_public_parcel_status(
    parcel_id: int,
    db: Session = Depends(get_db),
) -> PublicParcelStatus:
    return service.get_public_status(db, parcel_id)
