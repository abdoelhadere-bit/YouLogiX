from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AuthenticationError
from app.features.auth import repository
from app.features.auth.model import User, Role
from app.features.auth.security import decode_access_token
from app.core.errors import PermissionDeniedError



bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise AuthenticationError("Authentication is required.")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
        token_role = payload["role"]
    except (InvalidTokenError, KeyError, TypeError, ValueError) as error:
        raise AuthenticationError("The access token is invalid or expired.") from error

    user = repository.get_user_by_id(db, user_id)

    if user is None or not user.is_active or token_role != user.role.value:
        raise AuthenticationError("The access token is invalid or expired.")

    return user




def require_roles(*allowed_roles: Role):
    def check_role(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise PermissionDeniedError("You do not have permission.")

        return current_user

    return check_role

