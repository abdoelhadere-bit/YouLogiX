from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.entities import DeliveryZone


def list_zones(db: Session) -> list[DeliveryZone]:
    statement = select(DeliveryZone).order_by(DeliveryZone.name)
    return list(db.scalars(statement).all())


def find_zone_conflict(
    db: Session,
    *,
    name: str,
    postal_code: str,
) -> DeliveryZone | None:
    statement = select(DeliveryZone).where(
        or_(DeliveryZone.name == name, DeliveryZone.postal_code == postal_code)
    )
    return db.scalar(statement)


def create_zone(db: Session, *, name: str, postal_code: str) -> DeliveryZone:
    zone = DeliveryZone(name=name, postal_code=postal_code)
    db.add(zone)
    db.commit()
    db.refresh(zone)
    return zone
