from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.zones.model import DeliveryZone


def list_zones(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
) -> tuple[list[DeliveryZone], int]:
    sort_columns = {
        "name": DeliveryZone.name,
        "postal_code": DeliveryZone.postal_code,
        "created_at": DeliveryZone.created_at,
    }
    sort_column = sort_columns[sort_by]
    if sort_order == "desc":
        sort_column = sort_column.desc()

    statement = (
        select(DeliveryZone)
        .order_by(sort_column)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    zones = list(db.scalars(statement).all())
    total = db.scalar(select(func.count()).select_from(DeliveryZone)) or 0
    return zones, total


def get_zone(db: Session, zone_id: int) -> DeliveryZone | None:
    return db.get(DeliveryZone, zone_id)


def find_zone_conflict(
    db: Session,
    *,
    name: str,
    postal_code: str,
    except_id: int | None = None,
) -> DeliveryZone | None:
    statement = select(DeliveryZone).where(
        or_(DeliveryZone.name == name, DeliveryZone.postal_code == postal_code)
    )
    if except_id is not None:
        statement = statement.where(DeliveryZone.id != except_id)
    return db.scalar(statement)


def create_zone(db: Session, *, name: str, postal_code: str) -> DeliveryZone:
    zone = DeliveryZone(name=name, postal_code=postal_code)
    db.add(zone)
    db.commit()
    db.refresh(zone)
    return zone


def update_zone(
    db: Session,
    zone: DeliveryZone,
    *,
    name: str,
    postal_code: str,
) -> DeliveryZone:
    zone.name = name
    zone.postal_code = postal_code
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("The zone name or postal code is already used.") from error
    db.refresh(zone)
    return zone


def delete_zone(db: Session, zone: DeliveryZone) -> None:
    try:
        db.delete(zone)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("This zone is still used by a driver or a parcel.") from error
