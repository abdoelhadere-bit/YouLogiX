from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.auth.dependencies import require_roles
from app.features.auth.model import Role
from app.features.recipients import service
from app.features.recipients.schemas import RecipientInput, RecipientPage, RecipientRead


router = APIRouter(
    prefix="/recipients",
    tags=["recipients"],
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)


@router.get("", response_model=RecipientPage)
def get_recipients(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: Literal["last_name", "created_at"] = "last_name",
    sort_order: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
) -> RecipientPage:
    return service.list_recipients(
        db, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order
    )


@router.get("/{recipient_id}", response_model=RecipientRead)
def get_recipient(recipient_id: int, db: Session = Depends(get_db)) -> RecipientRead:
    return service.get_recipient(db, recipient_id)


@router.post("", response_model=RecipientRead, status_code=status.HTTP_201_CREATED)
def create_recipient(
    data: RecipientInput, db: Session = Depends(get_db)
) -> RecipientRead:
    return service.create_recipient(db, data)


@router.put("/{recipient_id}", response_model=RecipientRead)
def update_recipient(
    recipient_id: int, data: RecipientInput, db: Session = Depends(get_db)
) -> RecipientRead:
    return service.update_recipient(db, recipient_id, data)


@router.delete("/{recipient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipient(recipient_id: int, db: Session = Depends(get_db)) -> Response:
    service.delete_recipient(db, recipient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
