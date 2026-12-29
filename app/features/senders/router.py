from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.auth.dependencies import require_roles
from app.features.auth.model import Role
from app.features.senders import service
from app.features.senders.schemas import SenderInput, SenderPage, SenderRead


router = APIRouter(
    prefix="/senders",
    tags=["senders"],
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)


@router.get("", response_model=SenderPage)
def get_senders(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: Literal["last_name", "email", "created_at"] = "last_name",
    sort_order: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
) -> SenderPage:
    return service.list_senders(
        db, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order
    )


@router.get("/{sender_id}", response_model=SenderRead)
def get_sender(sender_id: int, db: Session = Depends(get_db)) -> SenderRead:
    return service.get_sender(db, sender_id)


@router.post("", response_model=SenderRead, status_code=status.HTTP_201_CREATED)
def create_sender(data: SenderInput, db: Session = Depends(get_db)) -> SenderRead:
    return service.create_sender(db, data)


@router.put("/{sender_id}", response_model=SenderRead)
def update_sender(
    sender_id: int, data: SenderInput, db: Session = Depends(get_db)
) -> SenderRead:
    return service.update_sender(db, sender_id, data)


@router.delete("/{sender_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sender(sender_id: int, db: Session = Depends(get_db)) -> Response:
    service.delete_sender(db, sender_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
