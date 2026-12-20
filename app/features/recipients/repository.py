from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.recipients.model import Recipient


def list_recipients(
    db: Session, *, page: int, page_size: int, sort_by: str, sort_order: str
) -> tuple[list[Recipient], int]:
    sort_columns = {
        "last_name": Recipient.last_name,
        "created_at": Recipient.created_at,
    }
    sort_column = sort_columns[sort_by]
    if sort_order == "desc":
        sort_column = sort_column.desc()
    statement = (
        select(Recipient)
        .order_by(sort_column)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    recipients = list(db.scalars(statement).all())
    total = db.scalar(select(func.count()).select_from(Recipient)) or 0
    return recipients, total


def get_recipient(db: Session, recipient_id: int) -> Recipient | None:
    return db.get(Recipient, recipient_id)


def create_recipient(db: Session, data: dict) -> Recipient:
    recipient = Recipient(**data)
    db.add(recipient)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("The recipient could not be saved.") from error
    db.refresh(recipient)
    return recipient


def update_recipient(db: Session, recipient: Recipient, data: dict) -> Recipient:
    for field, value in data.items():
        setattr(recipient, field, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("The recipient could not be updated.") from error
    db.refresh(recipient)
    return recipient


def delete_recipient(db: Session, recipient: Recipient) -> None:
    try:
        db.delete(recipient)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("This recipient is still linked to a parcel.") from error
