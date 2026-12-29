from datetime import datetime

from sqlalchemy import DateTime, ForeignKey,UniqueConstraint, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Driver(Base):
    __tablename__ = "drivers"
    __table_args__ = (UniqueConstraint("user_id", name="uq_drivers_user_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    vehicle: Mapped[str] = mapped_column(String(100), nullable=False)
    assigned_zone_id: Mapped[int] = mapped_column(
        ForeignKey("delivery_zones.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL", name="fk_drivers_user_id_users"),
        nullable=True,
    )
