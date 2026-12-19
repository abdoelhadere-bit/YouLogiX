from sqlalchemy.orm import Session

from app.features.zones import mapper, repository
from app.features.zones.schemas import ZoneCreate, ZoneRead


class ZoneAlreadyExistsError(Exception):
    pass


def list_zones(db: Session) -> list[ZoneRead]:
    zones = repository.list_zones(db)
    return [mapper.to_zone_read(zone) for zone in zones]


def create_zone(db: Session, data: ZoneCreate) -> ZoneRead:
    existing_zone = repository.find_zone_conflict(
        db,
        name=data.name,
        postal_code=data.postal_code,
    )
    if existing_zone is not None:
        raise ZoneAlreadyExistsError

    zone = repository.create_zone(
        db,
        name=data.name,
        postal_code=data.postal_code,
    )
    return mapper.to_zone_read(zone)
