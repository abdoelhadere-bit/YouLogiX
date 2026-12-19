"""Create the initial logistics schema.

Revision ID: 0001_initial_schema
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


parcel_status = sa.Enum(
    "created",
    "collected",
    "in_stock",
    "in_transit",
    "delivered",
    name="parcel_status",
    native_enum=False,
    create_constraint=True,
)
parcel_priority = sa.Enum(
    "normal",
    "high",
    "urgent",
    name="parcel_priority",
    native_enum=False,
    create_constraint=True,
)


def upgrade() -> None:
    op.create_table(
        "senders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("first_name", sa.String(length=80), nullable=False),
        sa.Column("last_name", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=False),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("email", name="uq_senders_email"),
    )
    op.create_table(
        "recipients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("first_name", sa.String(length=80), nullable=False),
        sa.Column("last_name", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=255)),
        sa.Column("phone", sa.String(length=30), nullable=False),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "delivery_zones",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("postal_code", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("name", name="uq_delivery_zones_name"),
        sa.UniqueConstraint("postal_code", name="uq_delivery_zones_postal_code"),
    )
    op.create_table(
        "drivers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("first_name", sa.String(length=80), nullable=False),
        sa.Column("last_name", sa.String(length=80), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=False),
        sa.Column("vehicle", sa.String(length=100), nullable=False),
        sa.Column("assigned_zone_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["assigned_zone_id"], ["delivery_zones.id"], ondelete="RESTRICT"),
    )
    op.create_table(
        "parcels",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("weight", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", parcel_status, server_default="created", nullable=False),
        sa.Column("priority", parcel_priority, server_default="normal", nullable=False),
        sa.Column("destination_city", sa.String(length=120), nullable=False),
        sa.Column("sender_id", sa.Integer(), nullable=False),
        sa.Column("recipient_id", sa.Integer(), nullable=False),
        sa.Column("zone_id", sa.Integer(), nullable=False),
        sa.Column("driver_id", sa.Integer()),
        sa.Column("deleted_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["sender_id"], ["senders.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["recipient_id"], ["recipients.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["zone_id"], ["delivery_zones.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["driver_id"], ["drivers.id"], ondelete="SET NULL"),
        sa.CheckConstraint("weight > 0", name="ck_parcels_weight_positive"),
    )
    op.create_table(
        "parcel_status_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("parcel_id", sa.Integer(), nullable=False),
        sa.Column(
            "old_status",
            sa.Enum(
                "created", "collected", "in_stock", "in_transit", "delivered",
                name="parcel_history_old_status", native_enum=False,
                create_constraint=True,
            ),
        ),
        sa.Column(
            "new_status",
            sa.Enum(
                "created", "collected", "in_stock", "in_transit", "delivered",
                name="parcel_history_new_status", native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("driver_id", sa.Integer()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["parcel_id"], ["parcels.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["driver_id"], ["drivers.id"], ondelete="SET NULL"),
    )


def downgrade() -> None:
    op.drop_table("parcel_status_history")
    op.drop_table("parcels")
    op.drop_table("drivers")
    op.drop_table("delivery_zones")
    op.drop_table("recipients")
    op.drop_table("senders")
