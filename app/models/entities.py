from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    DateTime,
    CheckConstraint,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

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


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Sender(TimestampMixin, Base):
    __tablename__ = "senders"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)

    parcels: Mapped[list["Parcel"]] = relationship(back_populates="sender")


class Recipient(TimestampMixin, Base):
    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)

    parcels: Mapped[list["Parcel"]] = relationship(back_populates="recipient")


class DeliveryZone(TimestampMixin, Base):
    __tablename__ = "delivery_zones"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    postal_code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)

    drivers: Mapped[list["Driver"]] = relationship(back_populates="zone")
    parcels: Mapped[list["Parcel"]] = relationship(back_populates="zone")


class Driver(TimestampMixin, Base):
    __tablename__ = "drivers"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    vehicle: Mapped[str] = mapped_column(String(100), nullable=False)
    assigned_zone_id: Mapped[int] = mapped_column(
        ForeignKey("delivery_zones.id", ondelete="RESTRICT"), nullable=False
    )

    zone: Mapped[DeliveryZone] = relationship(back_populates="drivers")
    parcels: Mapped[list["Parcel"]] = relationship(back_populates="driver")


class Parcel(TimestampMixin, Base):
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
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    sender: Mapped[Sender] = relationship(back_populates="parcels")
    recipient: Mapped[Recipient] = relationship(back_populates="parcels")
    zone: Mapped[DeliveryZone] = relationship(back_populates="parcels")
    driver: Mapped[Driver | None] = relationship(back_populates="parcels")
    status_history: Mapped[list["ParcelStatusHistory"]] = relationship(
        back_populates="parcel"
    )


class ParcelStatusHistory(TimestampMixin, Base):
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

    parcel: Mapped[Parcel] = relationship(back_populates="status_history")
    driver: Mapped[Driver | None] = relationship()
