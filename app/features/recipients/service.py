import logging

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.features.recipients import mapper, repository
from app.features.recipients.schemas import RecipientInput, RecipientPage, RecipientRead


logger = logging.getLogger(__name__)


def list_recipients(
    db: Session, *, page: int, page_size: int, sort_by: str, sort_order: str
) -> RecipientPage:
    recipients, total = repository.list_recipients(
        db, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order
    )
    return RecipientPage(
        items=[mapper.to_recipient_read(item) for item in recipients],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_recipient(db: Session, recipient_id: int) -> RecipientRead:
    recipient = repository.get_recipient(db, recipient_id)
    if recipient is None:
        raise NotFoundError("Recipient not found.")
    return mapper.to_recipient_read(recipient)


def create_recipient(db: Session, data: RecipientInput) -> RecipientRead:
    recipient = repository.create_recipient(db, data.model_dump())
    logger.info("Created recipient %s", recipient.id)
    return mapper.to_recipient_read(recipient)


def update_recipient(db: Session, recipient_id: int, data: RecipientInput) -> RecipientRead:
    recipient = repository.get_recipient(db, recipient_id)
    if recipient is None:
        raise NotFoundError("Recipient not found.")
    recipient = repository.update_recipient(db, recipient, data.model_dump())
    logger.info("Updated recipient %s", recipient.id)
    return mapper.to_recipient_read(recipient)


def delete_recipient(db: Session, recipient_id: int) -> None:
    recipient = repository.get_recipient(db, recipient_id)
    if recipient is None:
        raise NotFoundError("Recipient not found.")
    repository.delete_recipient(db, recipient)
    logger.info("Deleted recipient %s", recipient_id)
