from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.senders.model import Sender


def list_senders(
    db: Session, *, page: int, page_size: int, sort_by: str, sort_order: str
) -> tuple[list[Sender], int]:
    sort_columns = {
        "last_name": Sender.last_name,
        "email": Sender.email,
        "created_at": Sender.created_at,
    }
    sort_column = sort_columns[sort_by]
    if sort_order == "desc":
        sort_column = sort_column.desc()
    statement = select(Sender).order_by(sort_column).offset((page - 1) * page_size).limit(page_size)
    senders = list(db.scalars(statement).all())
    total = db.scalar(select(func.count()).select_from(Sender)) or 0
    return senders, total


def get_sender(db: Session, sender_id: int) -> Sender | None:
    return db.get(Sender, sender_id)


def find_email(db: Session, email: str, except_id: int | None = None) -> Sender | None:
    statement = select(Sender).where(Sender.email == email)
    if except_id is not None:
        statement = statement.where(Sender.id != except_id)
    return db.scalar(statement)


def create_sender(db: Session, data: dict) -> Sender:
    sender = Sender(**data)
    db.add(sender)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("A sender with this email already exists.") from error
    db.refresh(sender)
    return sender


def update_sender(db: Session, sender: Sender, data: dict) -> Sender:
    for field, value in data.items():
        setattr(sender, field, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("A sender with this email already exists.") from error
    db.refresh(sender)
    return sender


def delete_sender(db: Session, sender: Sender) -> None:
    try:
        db.delete(sender)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("This sender is still linked to a parcel.") from error

def get_sender_by_user_id(db: Session, user_id: int) -> Sender | None:
    statement = select(Sender).where(Sender.user_id == user_id)
    return db.scalar(statement)