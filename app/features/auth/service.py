from sqlalchemy.orm import Session

from app.features.auth import mapper, repository
from app.features.auth.model import Role
from app.features.auth.schemas import RegisterRequest, UserRead
from app.features.auth.security import hash_password
from app.core.errors import AuthenticationError
from app.features.auth.schemas import LoginRequest, TokenResponse
from app.features.auth.security import verify_password, create_access_token


def register_sender(db: Session, data: RegisterRequest) -> UserRead:
    user = repository.create_sender_account(
        db,
        email=str(data.email),
        password_hash=hash_password(data.password),
        role=Role.CLIENT_EXPEDITEUR,
        first_name=data.first_name,
        last_name=data.last_name,
        phone=data.phone,
        address=data.address,
    )

    return mapper.to_user_read(user)

def login(db: Session, data: LoginRequest) -> TokenResponse:
    user = repository.get_user_by_email(db, str(data.email))

    if (
        user is None
        or not user.is_active
        or not verify_password(data.password, user.password_hash)
    ):
        raise AuthenticationError("Email or password is incorrect.")

    token = create_access_token(user_id=user.id, role=user.role)
    return TokenResponse(access_token=token)