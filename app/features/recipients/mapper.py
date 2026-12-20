from app.features.recipients.model import Recipient
from app.features.recipients.schemas import RecipientRead


def to_recipient_read(recipient: Recipient) -> RecipientRead:
    return RecipientRead(
        id=recipient.id,
        first_name=recipient.first_name,
        last_name=recipient.last_name,
        email=recipient.email,
        phone=recipient.phone,
        address=recipient.address,
        created_at=recipient.created_at,
    )
