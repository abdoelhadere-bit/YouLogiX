from app.features.senders.model import Sender
from app.features.senders.schemas import SenderRead


def to_sender_read(sender: Sender) -> SenderRead:
    return SenderRead(
        id=sender.id,
        first_name=sender.first_name,
        last_name=sender.last_name,
        email=sender.email,
        phone=sender.phone,
        address=sender.address,
        created_at=sender.created_at,
    )
