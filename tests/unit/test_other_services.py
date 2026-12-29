import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import httpx
import pytest

from app.core.errors import AuthenticationError, ConflictError, NotFoundError
from app.features.auth import service as auth_service
from app.features.auth.model import Role
from app.features.auth.schemas import LoginRequest, RegisterRequest
from app.features.drivers import service as driver_service
from app.features.drivers.schemas import DriverCreate, DriverInput
from app.features.recipients import service as recipient_service
from app.features.recipients.schemas import RecipientInput
from app.features.senders import service as sender_service
from app.features.senders.schemas import SenderInput
from app.features.support import service as support_service
from app.features.zones import service as zone_service
from app.features.zones.schemas import ZoneCreate, ZoneUpdate


NOW = datetime.now(timezone.utc)


def zone():
    return SimpleNamespace(id=1, name="Centre", postal_code="10000", created_at=NOW)


def profile(**extra):
    values = {
        "id": 2,
        "first_name": "Amina",
        "last_name": "Amrani",
        "phone": "0600000000",
        "email": "amina@example.com",
        "address": "Rabat",
        "vehicle": "Van",
        "assigned_zone_id": 1,
        "created_at": NOW,
    }
    values.update(extra)
    return SimpleNamespace(**values)


def test_zone_service_success_paths(monkeypatch):
    item = zone()
    monkeypatch.setattr(zone_service.repository, "list_zones", lambda *a, **k: ([item], 1))
    monkeypatch.setattr(zone_service.repository, "get_zone", lambda *a: item)
    monkeypatch.setattr(zone_service.repository, "find_zone_conflict", lambda *a, **k: None)
    monkeypatch.setattr(zone_service.repository, "create_zone", lambda *a, **k: item)
    monkeypatch.setattr(zone_service.repository, "update_zone", lambda *a, **k: item)
    monkeypatch.setattr(zone_service.repository, "delete_zone", lambda *a: None)

    assert zone_service.list_zones(None, page=1, page_size=10, sort_by="name", sort_order="asc").total == 1
    assert zone_service.get_zone(None, 1).id == 1
    assert zone_service.create_zone(None, ZoneCreate(name="Centre", postal_code="10000")).id == 1
    assert zone_service.update_zone(None, 1, ZoneUpdate(name="Centre", postal_code="10000")).id == 1
    assert zone_service.delete_zone(None, 1) is None


def test_zone_service_errors(monkeypatch):
    monkeypatch.setattr(zone_service.repository, "get_zone", lambda *a: None)
    with pytest.raises(NotFoundError):
        zone_service.get_zone(None, 404)
    with pytest.raises(NotFoundError):
        zone_service.update_zone(None, 404, ZoneUpdate(name="Centre", postal_code="10000"))
    with pytest.raises(NotFoundError):
        zone_service.delete_zone(None, 404)

    item = zone()
    monkeypatch.setattr(zone_service.repository, "find_zone_conflict", lambda *a, **k: item)
    with pytest.raises(ConflictError):
        zone_service.create_zone(None, ZoneCreate(name="Centre", postal_code="10000"))
    monkeypatch.setattr(zone_service.repository, "get_zone", lambda *a: item)
    with pytest.raises(ConflictError):
        zone_service.update_zone(None, 1, ZoneUpdate(name="Centre", postal_code="10000"))


def test_sender_service_success_paths(monkeypatch):
    item = profile()
    monkeypatch.setattr(sender_service.repository, "list_senders", lambda *a, **k: ([item], 1))
    monkeypatch.setattr(sender_service.repository, "get_sender", lambda *a: item)
    monkeypatch.setattr(sender_service.repository, "find_email", lambda *a, **k: None)
    monkeypatch.setattr(sender_service.repository, "create_sender", lambda *a, **k: item)
    monkeypatch.setattr(sender_service.repository, "update_sender", lambda *a, **k: item)
    monkeypatch.setattr(sender_service.repository, "delete_sender", lambda *a: None)
    data = SenderInput(
        first_name="Amina", last_name="Amrani", email="amina@example.com",
        phone="0600000000", address="Rabat",
    )

    assert sender_service.list_senders(None, page=1, page_size=10, sort_by="last_name", sort_order="asc").total == 1
    assert sender_service.get_sender(None, 2).id == 2
    assert sender_service.create_sender(None, data).id == 2
    assert sender_service.update_sender(None, 2, data).id == 2
    assert sender_service.delete_sender(None, 2) is None


def test_sender_service_errors(monkeypatch):
    data = SenderInput(
        first_name="Amina", last_name="Amrani", email="amina@example.com",
        phone="0600000000", address="Rabat",
    )
    monkeypatch.setattr(sender_service.repository, "get_sender", lambda *a: None)
    with pytest.raises(NotFoundError):
        sender_service.get_sender(None, 404)
    with pytest.raises(NotFoundError):
        sender_service.update_sender(None, 404, data)
    with pytest.raises(NotFoundError):
        sender_service.delete_sender(None, 404)
    monkeypatch.setattr(sender_service.repository, "find_email", lambda *a, **k: profile())
    with pytest.raises(ConflictError):
        sender_service.create_sender(None, data)
    monkeypatch.setattr(sender_service.repository, "get_sender", lambda *a: profile())
    with pytest.raises(ConflictError):
        sender_service.update_sender(None, 2, data)


def test_recipient_service_success_paths(monkeypatch):
    item = profile()
    monkeypatch.setattr(recipient_service.repository, "list_recipients", lambda *a, **k: ([item], 1))
    monkeypatch.setattr(recipient_service.repository, "get_recipient", lambda *a: item)
    monkeypatch.setattr(recipient_service.repository, "create_recipient", lambda *a, **k: item)
    monkeypatch.setattr(recipient_service.repository, "update_recipient", lambda *a, **k: item)
    monkeypatch.setattr(recipient_service.repository, "delete_recipient", lambda *a: None)
    data = RecipientInput(
        first_name="Amina", last_name="Amrani", email="amina@example.com",
        phone="0600000000", address="Rabat",
    )

    assert recipient_service.list_recipients(None, page=1, page_size=10, sort_by="last_name", sort_order="asc").total == 1
    assert recipient_service.get_recipient(None, 2).id == 2
    assert recipient_service.create_recipient(None, data).id == 2
    assert recipient_service.update_recipient(None, 2, data).id == 2
    assert recipient_service.delete_recipient(None, 2) is None


def test_recipient_service_not_found(monkeypatch):
    data = RecipientInput(first_name="Amina", last_name="Amrani", phone="0600000000", address="Rabat")
    monkeypatch.setattr(recipient_service.repository, "get_recipient", lambda *a: None)
    with pytest.raises(NotFoundError):
        recipient_service.get_recipient(None, 404)
    with pytest.raises(NotFoundError):
        recipient_service.update_recipient(None, 404, data)
    with pytest.raises(NotFoundError):
        recipient_service.delete_recipient(None, 404)


def test_driver_service_success_paths(monkeypatch):
    item = profile()
    monkeypatch.setattr(driver_service.repository, "list_drivers", lambda *a, **k: ([item], 1))
    monkeypatch.setattr(driver_service.repository, "get_driver", lambda *a: item)
    monkeypatch.setattr(driver_service, "get_zone", lambda *a: zone())
    monkeypatch.setattr(driver_service.repository, "create_driver_account", lambda *a, **k: item)
    monkeypatch.setattr(driver_service.repository, "update_driver", lambda *a, **k: item)
    monkeypatch.setattr(driver_service.repository, "delete_driver", lambda *a: None)
    monkeypatch.setattr(driver_service, "hash_password", lambda password: "hashed")
    create_data = DriverCreate(
        first_name="Amina", last_name="Amrani", email="amina@example.com",
        password="password123", phone="0600000000", vehicle="Van", assigned_zone_id=1,
    )
    update_data = DriverInput(
        first_name="Amina", last_name="Amrani", phone="0600000000",
        vehicle="Van", assigned_zone_id=1,
    )

    assert driver_service.list_drivers(None, page=1, page_size=10, sort_by="last_name", sort_order="asc", zone_id=None).total == 1
    assert driver_service.get_driver(None, 2).id == 2
    assert driver_service.create_driver(None, create_data).id == 2
    assert driver_service.update_driver(None, 2, update_data).id == 2
    assert driver_service.delete_driver(None, 2) is None


def test_driver_service_not_found(monkeypatch):
    data = DriverInput(
        first_name="Amina", last_name="Amrani", phone="0600000000",
        vehicle="Van", assigned_zone_id=1,
    )
    monkeypatch.setattr(driver_service.repository, "get_driver", lambda *a: None)
    monkeypatch.setattr(driver_service, "get_zone", lambda *a: None)
    with pytest.raises(NotFoundError):
        driver_service.get_driver(None, 404)
    with pytest.raises(NotFoundError):
        driver_service.update_driver(None, 404, data)
    with pytest.raises(NotFoundError):
        driver_service.delete_driver(None, 404)
    create_data = DriverCreate(
        first_name="Amina", last_name="Amrani", email="amina@example.com",
        password="password123", phone="0600000000", vehicle="Van", assigned_zone_id=1,
    )
    with pytest.raises(NotFoundError):
        driver_service.create_driver(None, create_data)

    monkeypatch.setattr(driver_service.repository, "get_driver", lambda *a: profile())
    with pytest.raises(NotFoundError):
        driver_service.update_driver(None, 2, data)


def test_auth_service_register_and_login(monkeypatch):
    user = SimpleNamespace(
        id=1, email="client@example.com", role=Role.CLIENT_EXPEDITEUR,
        is_active=True, created_at=NOW, password_hash="stored-hash",
    )
    create_args = {}

    def fake_create(db, **kwargs):
        create_args.update(kwargs)
        return user

    monkeypatch.setattr(auth_service.repository, "create_sender_account", fake_create)
    monkeypatch.setattr(auth_service, "hash_password", lambda password: "hashed-password")
    register_data = RegisterRequest(
        first_name="Amina", last_name="Amrani", email="client@example.com",
        password="password123", phone="0600000000", address="Rabat",
    )
    assert auth_service.register_sender(None, register_data).id == 1
    assert create_args["role"] == Role.CLIENT_EXPEDITEUR
    assert create_args["password_hash"] == "hashed-password"

    monkeypatch.setattr(auth_service.repository, "get_user_by_email", lambda *a: user)
    monkeypatch.setattr(auth_service, "verify_password", lambda *a: True)
    monkeypatch.setattr(auth_service, "create_access_token", lambda **kwargs: "token")
    response = auth_service.login(
        None, LoginRequest(email="client@example.com", password="password123")
    )
    assert response.access_token == "token"


@pytest.mark.parametrize(
    "user,verified",
    [
        (None, False),
        (profile(is_active=False, password_hash="stored"), True),
        (profile(is_active=True, password_hash="stored"), False),
    ],
)
def test_auth_service_rejects_bad_login(monkeypatch, user, verified):
    monkeypatch.setattr(auth_service.repository, "get_user_by_email", lambda *a: user)
    monkeypatch.setattr(auth_service, "verify_password", lambda *a: verified)

    with pytest.raises(AuthenticationError):
        auth_service.login(None, LoginRequest(email="client@example.com", password="badpassword"))


def test_chatbot_service_success(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "Bonjour"}}]}

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url, json):
            return FakeResponse()

    monkeypatch.setattr(support_service.httpx, "AsyncClient", lambda **kwargs: FakeClient())
    assert asyncio.run(support_service.ask_chatbot("Bonjour")) == "Bonjour"


def test_chatbot_service_maps_connection_error(monkeypatch):
    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url, json):
            raise httpx.ConnectError("offline")

    monkeypatch.setattr(support_service.httpx, "AsyncClient", lambda **kwargs: FakeClient())
    with pytest.raises(Exception, match="chatbot is unavailable"):
        asyncio.run(support_service.ask_chatbot("Bonjour"))
