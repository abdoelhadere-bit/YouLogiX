from app.features.zones.schemas import ZoneRead
from app.models.entities import DeliveryZone


def to_zone_read(zone: DeliveryZone) -> ZoneRead:
    return ZoneRead(
        id=zone.id,
        name=zone.name,
        postal_code=zone.postal_code,
        created_at=zone.created_at,
    )
