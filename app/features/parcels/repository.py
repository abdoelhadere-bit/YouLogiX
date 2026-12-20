from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.features.parcels.model import Parcel, ParcelStatus, ParcelStatusHistory
from app.features.parcels.schemas import ParcelCreate, ParcelUpdate


def list_parcels(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
    status: str | None,
    zone_id: int | None,
    priority: str | None,
    city: str | None,
    sender_id: int | None,
    recipient_id: int | None,
    driver_id: int | None,
) -> tuple[list[Parcel], int]:
    sort_columns = {
        "created_at": Parcel.created_at,
        "weight": Parcel.weight,
        "status": Parcel.status,
        "priority": Parcel.priority,
        "destination_city": Parcel.destination_city,
    }
    sort_column = sort_columns[sort_by]
    if sort_order == "desc":
        sort_column = sort_column.desc()

    query = select(Parcel).where(Parcel.deleted_at.is_(None))
    count_query = select(func.count()).select_from(Parcel).where(Parcel.deleted_at.is_(None))

    if status is not None:
        query = query.where(Parcel.status == status)
        count_query = count_query.where(Parcel.status == status)
    if zone_id is not None:
        query = query.where(Parcel.zone_id == zone_id)
        count_query = count_query.where(Parcel.zone_id == zone_id)
    if priority is not None:
        query = query.where(Parcel.priority == priority)
        count_query = count_query.where(Parcel.priority == priority)
    if city is not None:
        query = query.where(Parcel.destination_city.ilike(f"%{city}%"))
        count_query = count_query.where(Parcel.destination_city.ilike(f"%{city}%"))
    if sender_id is not None:
        query = query.where(Parcel.sender_id == sender_id)
        count_query = count_query.where(Parcel.sender_id == sender_id)
    if recipient_id is not None:
        query = query.where(Parcel.recipient_id == recipient_id)
        count_query = count_query.where(Parcel.recipient_id == recipient_id)
    if driver_id is not None:
        query = query.where(Parcel.driver_id == driver_id)
        count_query = count_query.where(Parcel.driver_id == driver_id)

    query = query.order_by(sort_column).offset((page - 1) * page_size).limit(page_size)
    parcels = list(db.scalars(query).all())
    total = db.scalar(count_query) or 0
    return parcels, total


def get_parcel(db: Session, parcel_id: int) -> Parcel | None:
    statement = select(Parcel).where(
        Parcel.id == parcel_id,
        Parcel.deleted_at.is_(None),
    )
    return db.scalar(statement)


def create_parcel(db: Session, data: ParcelCreate) -> Parcel:
    parcel = Parcel(**data.model_dump())
    db.add(parcel)
    db.flush()
    history = ParcelStatusHistory(
        parcel_id=parcel.id,
        old_status=None,
        new_status=parcel.status,
    )
    db.add(history)
    db.commit()
    db.refresh(parcel)
    return parcel


def update_parcel(db: Session, parcel: Parcel, data: ParcelUpdate) -> Parcel:
    for field, value in data.model_dump().items():
        setattr(parcel, field, value)
    db.commit()
    db.refresh(parcel)
    return parcel


def update_status(
    db: Session,
    parcel: Parcel,
    new_status: ParcelStatus,
) -> Parcel:
    # Save the parcel and its history row in one database transaction.
    old_status = parcel.status
    parcel.status = new_status
    history = ParcelStatusHistory(
        parcel_id=parcel.id,
        old_status=old_status,
        new_status=new_status,
        driver_id=parcel.driver_id,
    )
    db.add(history)
    db.commit()
    db.refresh(parcel)
    return parcel


def assign_driver(db: Session, parcel: Parcel, driver_id: int) -> Parcel:
    parcel.driver_id = driver_id
    db.commit()
    db.refresh(parcel)
    return parcel


def delete_parcel(db: Session, parcel: Parcel) -> None:
    parcel.deleted_at = datetime.now(timezone.utc)
    db.commit()


def list_status_history(
    db: Session, *, parcel_id: int, page: int, page_size: int
) -> tuple[list[ParcelStatusHistory], int]:
    query = (
        select(ParcelStatusHistory)
        .where(ParcelStatusHistory.parcel_id == parcel_id)
        .order_by(ParcelStatusHistory.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    history = list(db.scalars(query).all())
    total = db.scalar(
        select(func.count())
        .select_from(ParcelStatusHistory)
        .where(ParcelStatusHistory.parcel_id == parcel_id)
    ) or 0
    return history, total
