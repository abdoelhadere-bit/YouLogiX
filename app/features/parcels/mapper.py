from app.features.parcels.model import Parcel, ParcelStatusHistory
from app.features.parcels.schemas import ParcelHistoryRead, ParcelRead


def to_parcel_read(parcel: Parcel) -> ParcelRead:
    return ParcelRead(
        id=parcel.id,
        description=parcel.description,
        weight=parcel.weight,
        status=parcel.status,
        priority=parcel.priority,
        destination_city=parcel.destination_city,
        sender_id=parcel.sender_id,
        recipient_id=parcel.recipient_id,
        zone_id=parcel.zone_id,
        driver_id=parcel.driver_id,
        created_at=parcel.created_at,
        updated_at=parcel.updated_at,
    )


def to_history_read(history: ParcelStatusHistory) -> ParcelHistoryRead:
    return ParcelHistoryRead(
        id=history.id,
        parcel_id=history.parcel_id,
        old_status=history.old_status,
        new_status=history.new_status,
        driver_id=history.driver_id,
        created_at=history.created_at,
    )
