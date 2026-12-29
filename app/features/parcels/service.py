import logging

from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError, PermissionDeniedError
from app.features.auth.model import Role, User
from app.features.drivers.repository import get_driver, get_driver_by_user_id
from app.features.parcels import mapper, repository
from app.features.parcels.model import ParcelStatus
from app.features.parcels.schemas import (
    DriverAssignment,
    ParcelCreate,
    ParcelHistoryPage,
    ParcelPage,
    ParcelRead,
    PublicParcelStatus,
    ParcelStatusUpdate,
    ParcelUpdate,
)
from app.features.recipients.repository import get_recipient
from app.features.senders.repository import get_sender, get_sender_by_user_id
from app.features.zones.repository import get_zone



logger = logging.getLogger(__name__)

# Only the next step in this list is allowed for each parcel.
NEXT_STATUS = {
    ParcelStatus.CREATED: ParcelStatus.COLLECTED,
    ParcelStatus.COLLECTED: ParcelStatus.IN_STOCK,
    ParcelStatus.IN_STOCK: ParcelStatus.IN_TRANSIT,
    ParcelStatus.IN_TRANSIT: ParcelStatus.DELIVERED,
}


def check_related_records(
    db: Session,
    *,
    sender_id: int,
    recipient_id: int,
    zone_id: int,
) -> None:
    if get_sender(db, sender_id) is None:
        raise NotFoundError("Sender not found.")
    if get_recipient(db, recipient_id) is None:
        raise NotFoundError("Recipient not found.")
    if get_zone(db, zone_id) is None:
        raise NotFoundError("Delivery zone not found.")


def list_parcels(
    db: Session,
    *,
    current_user: User,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
    status: ParcelStatus | None,
    zone_id: int | None,
    priority: str | None,
    city: str | None,
    sender_id: int | None,
    recipient_id: int | None,
    driver_id: int | None,
) -> ParcelPage:
    if current_user.role == Role.CLIENT_EXPEDITEUR:
        sender = get_sender_by_user_id(db, current_user.id)
        if sender is None:
            raise PermissionDeniedError("Sender profile not found.")
        sender_id = sender.id
        driver_id = None

    elif current_user.role == Role.LIVREUR:
        driver = get_driver_by_user_id(db, current_user.id)
        if driver is None:
            raise PermissionDeniedError("Driver profile not found.")
        driver_id = driver.id
        sender_id = None
    parcels, total = repository.list_parcels(
        db,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        status=status.value if status else None,
        zone_id=zone_id,
        priority=priority,
        city=city,
        sender_id=sender_id,
        recipient_id=recipient_id,
        driver_id=driver_id,
    )
    return ParcelPage(
        items=[mapper.to_parcel_read(parcel) for parcel in parcels],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_parcel(db: Session, parcel_id: int, current_user: User) -> ParcelRead:
    parcel = repository.get_parcel(db, parcel_id)
    if parcel is None:
        raise NotFoundError("Parcel not found.")

    if current_user.role == Role.CLIENT_EXPEDITEUR:
        sender = get_sender_by_user_id(db, current_user.id)
        if sender is None or parcel.sender_id != sender.id:
            raise PermissionDeniedError("You cannot access this parcel.")

    elif current_user.role == Role.LIVREUR:
        driver = get_driver_by_user_id(db, current_user.id)
        if driver is None or parcel.driver_id != driver.id:
            raise PermissionDeniedError("You cannot access this parcel.")

    return mapper.to_parcel_read(parcel)


def create_parcel(
    db: Session, data: ParcelCreate, current_user: User
) -> ParcelRead:
    if current_user.role == Role.CLIENT_EXPEDITEUR:
        sender = get_sender_by_user_id(db, current_user.id)
        if sender is None:
            raise PermissionDeniedError("Sender profile not found.")
        data = data.model_copy(update={"sender_id": sender.id})

    check_related_records(
        db,
        sender_id=data.sender_id,
        recipient_id=data.recipient_id,
        zone_id=data.zone_id,
    )
    parcel = repository.create_parcel(db, data)
    logger.info("Created parcel %s", parcel.id)
    return mapper.to_parcel_read(parcel)


def update_parcel(db: Session, parcel_id: int, data: ParcelUpdate) -> ParcelRead:
    parcel = repository.get_parcel(db, parcel_id)
    if parcel is None:
        raise NotFoundError("Parcel not found.")
    check_related_records(
        db,
        sender_id=data.sender_id,
        recipient_id=data.recipient_id,
        zone_id=data.zone_id,
    )
    parcel = repository.update_parcel(db, parcel, data)
    logger.info("Updated parcel %s", parcel.id)
    return mapper.to_parcel_read(parcel)


def change_status(
    db: Session,
    parcel_id: int,
    data: ParcelStatusUpdate,
    current_user: User,
) -> ParcelRead:
    parcel = repository.get_parcel(db, parcel_id)
    if parcel is None:
        raise NotFoundError("Parcel not found.")

    if current_user.role == Role.LIVREUR:
        driver = get_driver_by_user_id(db, current_user.id)
        if driver is None or parcel.driver_id != driver.id:
            raise PermissionDeniedError("You cannot update this parcel.")

    if NEXT_STATUS.get(parcel.status) != data.status:
        raise ConflictError("The parcel must move to the next delivery status.")

    parcel = repository.update_status(db, parcel, data.status)
    logger.info("Parcel %s status changed to %s", parcel.id, parcel.status.value)
    return mapper.to_parcel_read(parcel)


def assign_driver(
    db: Session, parcel_id: int, data: DriverAssignment
) -> ParcelRead:
    parcel = repository.get_parcel(db, parcel_id)
    if parcel is None:
        raise NotFoundError("Parcel not found.")
    driver = get_driver(db, data.driver_id)
    if driver is None:
        raise NotFoundError("Driver not found.")
    if driver.assigned_zone_id != parcel.zone_id:
        raise ConflictError("The driver is assigned to a different delivery zone.")
    parcel = repository.assign_driver(db, parcel, driver.id)
    logger.info("Assigned driver %s to parcel %s", driver.id, parcel.id)
    return mapper.to_parcel_read(parcel)


def delete_parcel(db: Session, parcel_id: int) -> None:
    parcel = repository.get_parcel(db, parcel_id)
    if parcel is None:
        raise NotFoundError("Parcel not found.")
    repository.delete_parcel(db, parcel)
    logger.info("Deleted parcel %s", parcel_id)


def get_status_history(
    db: Session,
    *,
    parcel_id: int,
    page: int,
    page_size: int,
    current_user: User,
) -> ParcelHistoryPage:
    get_parcel(db, parcel_id, current_user)

    history, total = repository.list_status_history(
        db, parcel_id=parcel_id, page=page, page_size=page_size
    )
    return ParcelHistoryPage(
        items=[mapper.to_history_read(item) for item in history],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_public_status(db: Session, parcel_id: int) -> PublicParcelStatus:
    parcel = repository.get_parcel(db, parcel_id)
    if parcel is None:
        raise NotFoundError("Parcel not found.")
    return PublicParcelStatus(
        status=parcel.status,
        last_updated_at=parcel.updated_at,
        destination_city=parcel.destination_city,
    )
