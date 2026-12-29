from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.auth import service
from app.features.auth.schemas import RegisterRequest, UserRead
from app.features.auth.schemas import LoginRequest, TokenResponse
from app.features.auth import mapper
from app.features.auth.dependencies import get_current_user
from app.features.auth.model import User



router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db),
) -> UserRead:
    return service.register_sender(db, data)

@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return service.login(db, data)

@router.get("/me", response_model=UserRead)
def get_me(
    current_user: User = Depends(get_current_user),
) -> UserRead:
    return mapper.to_user_read(current_user)