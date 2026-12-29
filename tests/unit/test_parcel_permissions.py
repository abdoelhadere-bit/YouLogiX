from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.core.errors import ConflictError, NotFoundError, PermissionDeniedError
from app.features.auth.model import Role
from app.features.parcels import service
from app.features.parcels.model import ParcelPriority, ParcelStatus
from app.features.parcels.schemas import (
    DriverAssignment,
    ParcelCreate,
    ParcelStatusUpdate,
    ParcelUpdate,
)


NOW = datetime.now(timezone.utc)


def make_user(role: Role, user_id: int = 5):
    return SimpleNamespace(id=user_id, role=role)


def make_parcel(**updates):
    values = {
        "id": 20,
        "description": "Documents",
        "weight": Decimal("1.50"),
        "status": ParcelStatus.CREATED,
        "priority": ParcelPriority.NORMAL,
        "destination_city": "Rabat",
        "sender_id": 8,
        "recipient_id": 9,
        "zone_id": 4,
        "driver_id": 11,
        "created_at": NOW,
        "updated_at": NOW,
    }
    values.update(updates)
    return SimpleNamespace(**values)


def test_sender_can_read_own_parcel_but_not_another(monkeypatch):
    parcel = make_parcel(sender_id=8)
    monkeypatch.setattr(service.repository, "get_parcel", lambda db, parcel_id: parcel)
    monkeypatch.setattr(
        service, "get_sender_by_user_id", lambda db, user_id: SimpleNamespace(id=8)
    )

    result = service.get_parcel(None, parcel.id, make_user(Role.CLIENT_EXPEDITEUR))
    assert result.id == parcel.id

    monkeypatch.setattr(
        service, "get_sender_by_user_id", lambda db, user_id: SimpleNamespace(id=99)
    )
    with pytest.raises(PermissionDeniedError):
        service.get_parcel(None, parcel.id, make_user(Role.CLIENT_EXPEDITEUR))


def test_driver_can_read_only_assigned_parcel(monkeypatch):
    parcel = make_parcel(driver_id=11)
    monkeypatch.setattr(service.repository, "get_parcel", lambda db, parcel_id: parcel)
    monkeypatch.setattr(
        service, "get_driver_by_user_id", lambda db, user_id: SimpleNamespace(id=11)
    )
    assert service.get_parcel(None, parcel.id, make_user(Role.LIVREUR)).id == parcel.id

    monkeypatch.setattr(
        service, "get_driver_by_user_id", lambda db, user_id: SimpleNamespace(id=12)
    )
    with pytest.raises(PermissionDeniedError):
        service.get_parcel(None, parcel.id, make_user(Role.LIVREUR))


def test_missing_parcel_returns_not_found(monkeypatch):
    monkeypatch.setattr(service.repository, "get_parcel", lambda db, parcel_id: None)

    with pytest.raises(NotFoundError):
        service.get_parcel(None, 404, make_user(Role.GESTIONNAIRE))


def test_sender_parcel_list_is_scoped_to_their_profile(monkeypatch):
    calls = {}

    def fake_list(db, **filters):
        calls.update(filters)
        return [], 0

    monkeypatch.setattr(service.repository, "list_parcels", fake_list)
    monkeypatch.setattr(
        service, "get_sender_by_user_id", lambda db, user_id: SimpleNamespace(id=8)
    )
    result = service.list_parcels(
        None,
        current_user=make_user(Role.CLIENT_EXPEDITEUR),
        page=1,
        page_size=20,
        sort_by="created_at",
        sort_order="desc",
        status=None,
        zone_id=None,
        priority=None,
        city=None,
        sender_id=999,
        recipient_id=None,
        driver_id=999,
    )

    assert result.total == 0
    assert calls["sender_id"] == 8
    assert calls["driver_id"] is None


def test_driver_parcel_list_is_scoped_to_assigned_driver(monkeypatch):
    calls = {}

    def fake_list(db, **filters):
        calls.update(filters)
        return [], 0

    monkeypatch.setattr(service.repository, "list_parcels", fake_list)
    monkeypatch.setattr(
        service, "get_driver_by_user_id", lambda db, user_id: SimpleNamespace(id=11)
    )
    service.list_parcels(
        None,
        current_user=make_user(Role.LIVREUR),
        page=1,
        page_size=20,
        sort_by="created_at",
        sort_order="desc",
        status=None,
        zone_id=None,
        priority=None,
        city=None,
        sender_id=999,
        recipient_id=None,
        driver_id=999,
    )

    assert calls["driver_id"] == 11
    assert calls["sender_id"] is None


@pytest.mark.parametrize(
    "role,lookup_name",
    [
        (Role.CLIENT_EXPEDITEUR, "get_sender_by_user_id"),
        (Role.LIVREUR, "get_driver_by_user_id"),
    ],
)
def test_parcel_list_rejects_user_without_business_profile(monkeypatch, role, lookup_name):
    monkeypatch.setattr(service, lookup_name, lambda *args: None)

    with pytest.raises(PermissionDeniedError):
        service.list_parcels(
            None,
            current_user=make_user(role),
            page=1,
            page_size=10,
            sort_by="created_at",
            sort_order="desc",
            status=None,
            zone_id=None,
            priority=None,
            city=None,
            sender_id=None,
            recipient_id=None,
            driver_id=None,
        )


def test_sender_cannot_create_parcel_for_another_sender(monkeypatch):
    created = {}
    data = ParcelCreate(
        description="Documents",
        weight="1.50",
        destination_city="Rabat",
        sender_id=999,
        recipient_id=9,
        zone_id=4,
    )
    monkeypatch.setattr(
        service, "get_sender_by_user_id", lambda db, user_id: SimpleNamespace(id=8)
    )
    monkeypatch.setattr(service, "check_related_records", lambda *args, **kwargs: None)

    def fake_create(db, parcel_data):
        created["sender_id"] = parcel_data.sender_id
        return make_parcel(sender_id=parcel_data.sender_id)

    monkeypatch.setattr(service.repository, "create_parcel", fake_create)
    result = service.create_parcel(None, data, make_user(Role.CLIENT_EXPEDITEUR))

    assert result.sender_id == 8
    assert created["sender_id"] == 8


def test_public_status_only_contains_public_fields(monkeypatch):
    parcel = make_parcel()
    monkeypatch.setattr(service.repository, "get_parcel", lambda db, parcel_id: parcel)

    result = service.get_public_status(None, parcel.id)

    assert result.status == ParcelStatus.CREATED
    assert result.destination_city == "Rabat"
    assert result.last_updated_at == NOW
    assert not hasattr(result, "sender_id")


@pytest.mark.parametrize("missing", ["sender", "recipient", "zone"])
def test_related_record_validation_rejects_missing_row(monkeypatch, missing):
    monkeypatch.setattr(
        service, "get_sender", lambda *args: None if missing == "sender" else object()
    )
    monkeypatch.setattr(
        service, "get_recipient", lambda *args: None if missing == "recipient" else object()
    )
    monkeypatch.setattr(
        service, "get_zone", lambda *args: None if missing == "zone" else object()
    )

    with pytest.raises(NotFoundError):
        service.check_related_records(None, sender_id=1, recipient_id=2, zone_id=3)


def test_manager_can_create_and_update_parcel(monkeypatch):
    parcel = make_parcel()
    data = ParcelCreate(
        description="Documents", weight="1.50", destination_city="Rabat",
        sender_id=8, recipient_id=9, zone_id=4,
    )
    update_data = ParcelUpdate(
        description="Updated", weight="2.00", priority=ParcelPriority.HIGH,
        destination_city="Casa", sender_id=8, recipient_id=9, zone_id=4,
    )
    monkeypatch.setattr(service, "check_related_records", lambda *a, **k: None)
    monkeypatch.setattr(service.repository, "create_parcel", lambda *a: parcel)
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: parcel)
    monkeypatch.setattr(service.repository, "update_parcel", lambda *a: parcel)

    assert service.create_parcel(None, data, make_user(Role.GESTIONNAIRE)).id == parcel.id
    assert service.update_parcel(None, parcel.id, update_data).id == parcel.id


def test_create_parcel_rejects_sender_without_profile(monkeypatch):
    monkeypatch.setattr(service, "get_sender_by_user_id", lambda *a: None)
    data = ParcelCreate(
        description="Documents", weight="1.50", destination_city="Rabat",
        sender_id=8, recipient_id=9, zone_id=4,
    )

    with pytest.raises(PermissionDeniedError):
        service.create_parcel(None, data, make_user(Role.CLIENT_EXPEDITEUR))


def test_update_parcel_missing_row(monkeypatch):
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: None)
    data = ParcelUpdate(
        description="Updated", weight="2.00", priority=ParcelPriority.HIGH,
        destination_city="Casa", sender_id=8, recipient_id=9, zone_id=4,
    )
    with pytest.raises(NotFoundError):
        service.update_parcel(None, 404, data)


def test_manager_can_change_status_and_driver_cannot_change_unassigned_parcel(monkeypatch):
    parcel = make_parcel(status=ParcelStatus.CREATED)
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: parcel)
    monkeypatch.setattr(service.repository, "update_status", lambda db, p, status: p)
    update = ParcelStatusUpdate(status=ParcelStatus.COLLECTED)

    assert service.change_status(None, parcel.id, update, make_user(Role.GESTIONNAIRE)).id == parcel.id

    monkeypatch.setattr(
        service, "get_driver_by_user_id", lambda *a: SimpleNamespace(id=99)
    )
    with pytest.raises(PermissionDeniedError):
        service.change_status(None, parcel.id, update, make_user(Role.LIVREUR))


def test_status_change_rejects_missing_parcel(monkeypatch):
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: None)
    with pytest.raises(NotFoundError):
        service.change_status(
            None,
            404,
            ParcelStatusUpdate(status=ParcelStatus.COLLECTED),
            make_user(Role.GESTIONNAIRE),
        )


def test_driver_can_advance_assigned_parcel_status(monkeypatch):
    parcel = make_parcel(status=ParcelStatus.CREATED, driver_id=11)
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: parcel)
    monkeypatch.setattr(
        service, "get_driver_by_user_id", lambda *a: SimpleNamespace(id=11)
    )
    monkeypatch.setattr(service.repository, "update_status", lambda db, p, status: p)

    result = service.change_status(
        None, parcel.id, ParcelStatusUpdate(status=ParcelStatus.COLLECTED), make_user(Role.LIVREUR)
    )
    assert result.id == parcel.id


def test_parcel_can_follow_complete_status_lifecycle(monkeypatch):
    parcel = make_parcel(status=ParcelStatus.CREATED)
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: parcel)

    def update_status(db, current_parcel, new_status):
        current_parcel.status = new_status
        return current_parcel

    monkeypatch.setattr(service.repository, "update_status", update_status)
    user = make_user(Role.GESTIONNAIRE)

    for next_status in (
        ParcelStatus.COLLECTED,
        ParcelStatus.IN_STOCK,
        ParcelStatus.IN_TRANSIT,
        ParcelStatus.DELIVERED,
    ):
        result = service.change_status(
            None,
            parcel.id,
            ParcelStatusUpdate(status=next_status),
            user,
        )
        assert result.status == next_status


def test_assign_driver_checks_parcel_zone_and_driver(monkeypatch):
    parcel = make_parcel(zone_id=4)
    assignment = DriverAssignment(driver_id=11)
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: parcel)
    monkeypatch.setattr(service, "get_driver", lambda *a: None)
    with pytest.raises(NotFoundError):
        service.assign_driver(None, parcel.id, assignment)

    monkeypatch.setattr(service, "get_driver", lambda *a: SimpleNamespace(id=11, assigned_zone_id=5))
    with pytest.raises(ConflictError):
        service.assign_driver(None, parcel.id, assignment)

    driver = SimpleNamespace(id=11, assigned_zone_id=4)
    monkeypatch.setattr(service, "get_driver", lambda *a: driver)
    monkeypatch.setattr(service.repository, "assign_driver", lambda db, p, driver_id: p)
    assert service.assign_driver(None, parcel.id, assignment).id == parcel.id


def test_assign_and_delete_missing_parcel(monkeypatch):
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: None)
    with pytest.raises(NotFoundError):
        service.assign_driver(None, 404, DriverAssignment(driver_id=11))
    with pytest.raises(NotFoundError):
        service.delete_parcel(None, 404)


def test_delete_parcel_and_read_status_history(monkeypatch):
    parcel = make_parcel()
    history = SimpleNamespace(
        id=1,
        parcel_id=parcel.id,
        old_status=None,
        new_status=ParcelStatus.CREATED,
        driver_id=None,
        created_at=NOW,
    )
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: parcel)
    deleted = []
    monkeypatch.setattr(service.repository, "delete_parcel", lambda db, p: deleted.append(p.id))
    monkeypatch.setattr(service.repository, "list_status_history", lambda *a, **k: ([history], 1))

    assert service.delete_parcel(None, parcel.id) is None
    assert deleted == [parcel.id]
    page = service.get_status_history(
        None, parcel_id=parcel.id, page=1, page_size=10,
        current_user=make_user(Role.GESTIONNAIRE),
    )
    assert page.total == 1
    assert page.items[0].new_status == ParcelStatus.CREATED


def test_public_status_returns_not_found_for_missing_parcel(monkeypatch):
    monkeypatch.setattr(service.repository, "get_parcel", lambda *a: None)
    with pytest.raises(NotFoundError):
        service.get_public_status(None, 404)
