import logging

from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError
from app.features.zones import mapper, repository
from app.features.zones.schemas import ZoneCreate, ZonePage, ZoneRead, ZoneUpdate


logger = logging.getLogger(__name__)


def list_zones(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
) -> ZonePage:
    zones, total = repository.list_zones(
        db,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return ZonePage(
        items=[mapper.to_zone_read(zone) for zone in zones],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_zone(db: Session, zone_id: int) -> ZoneRead:
    zone = repository.get_zone(db, zone_id)
    if zone is None:
        raise NotFoundError("Delivery zone not found.")
    return mapper.to_zone_read(zone)


def create_zone(db: Session, data: ZoneCreate) -> ZoneRead:
    existing_zone = repository.find_zone_conflict(
        db,
        name=data.name,
        postal_code=data.postal_code,
    )
    if existing_zone is not None:
        raise ConflictError("The zone name or postal code is already used.")

    zone = repository.create_zone(
        db,
        name=data.name,
        postal_code=data.postal_code,
    )
    logger.info("Created delivery zone %s", zone.id)
    return mapper.to_zone_read(zone)


def update_zone(db: Session, zone_id: int, data: ZoneUpdate) -> ZoneRead:
    zone = repository.get_zone(db, zone_id)
    if zone is None:
        raise NotFoundError("Delivery zone not found.")

    existing_zone = repository.find_zone_conflict(
        db,
        name=data.name,
        postal_code=data.postal_code,
        except_id=zone_id,
    )
    if existing_zone is not None:
        raise ConflictError("The zone name or postal code is already used.")

    zone = repository.update_zone(
        db, zone, name=data.name, postal_code=data.postal_code
    )
    logger.info("Updated delivery zone %s", zone.id)
    return mapper.to_zone_read(zone)


def delete_zone(db: Session, zone_id: int) -> None:
    zone = repository.get_zone(db, zone_id)
    if zone is None:
        raise NotFoundError("Delivery zone not found.")
    repository.delete_zone(db, zone)
    logger.info("Deleted delivery zone %s", zone_id)
