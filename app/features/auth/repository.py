from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.auth.model import Role, User
from app.features.senders.model import Sender


def get_user_by_email(db: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    return db.scalar(statement)


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def create_sender_account(
    db: Session,
    *,
    email: str,
    password_hash: str,
    first_name: str,
    last_name: str,
    phone: str,
    address: str,
    role: Role
) -> User:
    user = User(
        email=email,
        password_hash=password_hash,
        role=role,
        is_active=True,
    )

    try:
        db.add(user)
        db.flush()

        sender = Sender(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            address=address,
            user_id=user.id,
        )
        db.add(sender)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("This email address is already registered.") from error

    db.refresh(user)
    return user