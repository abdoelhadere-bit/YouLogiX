import logging

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.features.drivers import mapper, repository
from app.features.auth.security import hash_password
from app.features.drivers.schemas import DriverCreate, DriverInput, DriverPage, DriverRead
from app.features.zones.repository import get_zone

logger = logging.getLogger(__name__)


def list_drivers(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
    zone_id: int | None,
) -> DriverPage:
    drivers, total = repository.list_drivers(
        db,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        zone_id=zone_id,
    )
    return DriverPage(
        items=[mapper.to_driver_read(driver) for driver in drivers],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_driver(db: Session, driver_id: int) -> DriverRead:
    driver = repository.get_driver(db, driver_id)
    if driver is None:
        raise NotFoundError("Driver not found.")
    return mapper.to_driver_read(driver)


def create_driver(db: Session, data: DriverCreate) -> DriverRead:
    if get_zone(db, data.assigned_zone_id) is None:
        raise NotFoundError("Delivery zone not found.")
    profile_data = data.model_dump(exclude={"email", "password"})
    driver = repository.create_driver_account(
        db,
        profile_data=profile_data,
        email=str(data.email),
        password_hash=hash_password(data.password),
    )
    logger.info("Created driver %s", driver.id)
    return mapper.to_driver_read(driver)


def update_driver(db: Session, driver_id: int, data: DriverInput) -> DriverRead:
    driver = repository.get_driver(db, driver_id)
    if driver is None:
        raise NotFoundError("Driver not found.")
    if get_zone(db, data.assigned_zone_id) is None:
        raise NotFoundError("Delivery zone not found.")
    driver = repository.update_driver(db, driver, data.model_dump())
    logger.info("Updated driver %s", driver.id)
    return mapper.to_driver_read(driver)


def delete_driver(db: Session, driver_id: int) -> None:
    driver = repository.get_driver(db, driver_id)
    if driver is None:
        raise NotFoundError("Driver not found.")
    repository.delete_driver(db, driver)
    logger.info("Deleted driver %s", driver_id)
