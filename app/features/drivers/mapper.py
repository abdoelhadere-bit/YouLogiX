from app.features.drivers.model import Driver
from app.features.drivers.schemas import DriverRead


def to_driver_read(driver: Driver) -> DriverRead:
    return DriverRead(
        id=driver.id,
        first_name=driver.first_name,
        last_name=driver.last_name,
        phone=driver.phone,
        vehicle=driver.vehicle,
        assigned_zone_id=driver.assigned_zone_id,
        created_at=driver.created_at,
    )
