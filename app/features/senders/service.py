import logging

from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError
from app.features.senders import mapper, repository
from app.features.senders.schemas import SenderInput, SenderPage, SenderRead


logger = logging.getLogger(__name__)


def list_senders(
    db: Session, *, page: int, page_size: int, sort_by: str, sort_order: str
) -> SenderPage:
    senders, total = repository.list_senders(
        db, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order
    )
    return SenderPage(
        items=[mapper.to_sender_read(sender) for sender in senders],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_sender(db: Session, sender_id: int) -> SenderRead:
    sender = repository.get_sender(db, sender_id)
    if sender is None:
        raise NotFoundError("Sender not found.")
    return mapper.to_sender_read(sender)


def create_sender(db: Session, data: SenderInput) -> SenderRead:
    if repository.find_email(db, str(data.email)) is not None:
        raise ConflictError("A sender with this email already exists.")
    sender = repository.create_sender(db, data.model_dump())
    logger.info("Created sender %s", sender.id)
    return mapper.to_sender_read(sender)


def update_sender(db: Session, sender_id: int, data: SenderInput) -> SenderRead:
    sender = repository.get_sender(db, sender_id)
    if sender is None:
        raise NotFoundError("Sender not found.")
    if repository.find_email(db, str(data.email), except_id=sender_id) is not None:
        raise ConflictError("A sender with this email already exists.")
    sender = repository.update_sender(db, sender, data.model_dump())
    logger.info("Updated sender %s", sender.id)
    return mapper.to_sender_read(sender)


def delete_sender(db: Session, sender_id: int) -> None:
    sender = repository.get_sender(db, sender_id)
    if sender is None:
        raise NotFoundError("Sender not found.")
    repository.delete_sender(db, sender)
    logger.info("Deleted sender %s", sender_id)
