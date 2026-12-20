from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ParcelStatus(str, Enum):
    CREATED = "created"
    COLLECTED = "collected"
    IN_STOCK = "in_stock"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"


class ParcelPriority(str, Enum):
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


def enum_values(enum_type: type[Enum]) -> list[str]:
    return [item.value for item in enum_type]


class Parcel(Base):
    __tablename__ = "parcels"
    __table_args__ = (CheckConstraint("weight > 0", name="ck_parcels_weight_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[ParcelStatus] = mapped_column(
        SqlEnum(
            ParcelStatus,
            name="parcel_status",
            native_enum=False,
            create_constraint=True,
            values_callable=enum_values,
        ),
        default=ParcelStatus.CREATED,
        server_default=ParcelStatus.CREATED.value,
        nullable=False,
    )
    priority: Mapped[ParcelPriority] = mapped_column(
        SqlEnum(
            ParcelPriority,
            name="parcel_priority",
            native_enum=False,
            create_constraint=True,
            values_callable=enum_values,
        ),
        default=ParcelPriority.NORMAL,
        server_default=ParcelPriority.NORMAL.value,
        nullable=False,
    )
    destination_city: Mapped[str] = mapped_column(String(120), nullable=False)
    sender_id: Mapped[int] = mapped_column(
        ForeignKey("senders.id", ondelete="RESTRICT"), nullable=False
    )
    recipient_id: Mapped[int] = mapped_column(
        ForeignKey("recipients.id", ondelete="RESTRICT"), nullable=False
    )
    zone_id: Mapped[int] = mapped_column(
        ForeignKey("delivery_zones.id", ondelete="RESTRICT"), nullable=False
    )
    driver_id: Mapped[int | None] = mapped_column(
        ForeignKey("drivers.id", ondelete="SET NULL")
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class ParcelStatusHistory(Base):
    __tablename__ = "parcel_status_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    parcel_id: Mapped[int] = mapped_column(
        ForeignKey("parcels.id", ondelete="RESTRICT"), nullable=False
    )
    old_status: Mapped[ParcelStatus | None] = mapped_column(
        SqlEnum(
            ParcelStatus,
            name="parcel_history_old_status",
            native_enum=False,
            create_constraint=True,
            values_callable=enum_values,
        )
    )
    new_status: Mapped[ParcelStatus] = mapped_column(
        SqlEnum(
            ParcelStatus,
            name="parcel_history_new_status",
            native_enum=False,
            create_constraint=True,
            values_callable=enum_values,
        ),
        nullable=False,
    )
    driver_id: Mapped[int | None] = mapped_column(
        ForeignKey("drivers.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
