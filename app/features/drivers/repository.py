from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.features.auth.model import Role, User
from app.features.drivers.model import Driver


def list_drivers(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
    zone_id: int | None,
) -> tuple[list[Driver], int]:
    sort_columns = {
        "last_name": Driver.last_name,
        "created_at": Driver.created_at,
    }
    sort_column = sort_columns[sort_by]
    if sort_order == "desc":
        sort_column = sort_column.desc()

    query = select(Driver)
    count_query = select(func.count()).select_from(Driver)
    if zone_id is not None:
        query = query.where(Driver.assigned_zone_id == zone_id)
        count_query = count_query.where(Driver.assigned_zone_id == zone_id)

    query = query.order_by(sort_column).offset((page - 1) * page_size).limit(page_size)
    drivers = list(db.scalars(query).all())
    total = db.scalar(count_query) or 0
    return drivers, total


def get_driver(db: Session, driver_id: int) -> Driver | None:
    return db.get(Driver, driver_id)


def create_driver(db: Session, data: dict) -> Driver:
    driver = Driver(**data)
    db.add(driver)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("The driver could not be saved.") from error
    db.refresh(driver)
    return driver


def create_driver_account(
    db: Session,
    *,
    profile_data: dict,
    email: str,
    password_hash: str,
) -> Driver:
    user = User(
        email=email,
        password_hash=password_hash,
        role=Role.LIVREUR,
        is_active=True,
    )
    try:
        db.add(user)
        db.flush()
        driver = Driver(**profile_data, user_id=user.id)
        db.add(driver)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("This email address is already registered.") from error
    db.refresh(driver)
    return driver


def update_driver(db: Session, driver: Driver, data: dict) -> Driver:
    for field, value in data.items():
        setattr(driver, field, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ConflictError("The driver could not be updated.") from error
    db.refresh(driver)
    return driver


def delete_driver(db: Session, driver: Driver) -> None:
    db.delete(driver)
    db.commit()

def get_driver_by_user_id(db: Session, user_id: int) -> Driver | None:
    statement = select(Driver).where(Driver.user_id == user_id)
    return db.scalar(statement)
