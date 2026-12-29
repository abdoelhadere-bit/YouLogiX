from app.features.auth.model import Role, User
from app.features.auth.security import hash_password
from app.features.drivers.model import Driver
from app.features.parcels.model import ParcelStatus
from app.features.recipients.model import Recipient
from app.features.senders.model import Sender
from app.features.zones.model import DeliveryZone


def register_payload(email: str) -> dict[str, str]:
    return {
        "first_name": "Salma",
        "last_name": "Test",
        "email": email,
        "password": "integration-password-123",
        "phone": "0600000000",
        "address": "Rabat",
    }


def login(client, email: str, password: str = "integration-password-123") -> str:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_register_login_me_and_protected_route(api_client):
    client, _ = api_client
    response = client.post("/auth/register", json=register_payload("client-one@example.com"))
    assert response.status_code == 201
    assert response.json()["role"] == Role.CLIENT_EXPEDITEUR.value
    assert "password_hash" not in response.json()

    assert client.get("/auth/me").status_code == 401
    token = login(client, "client-one@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "client-one@example.com"
    assert client.get("/zones", headers=headers).status_code == 403
    assert client.get("/zones").status_code == 401


def test_parcel_owner_driver_status_and_public_tracking(api_client):
    client, SessionLocal = api_client
    manager_email = "manager@example.com"
    with SessionLocal() as db:
        manager = User(
            email=manager_email,
            password_hash=hash_password("manager-password-123"),
            role=Role.GESTIONNAIRE,
            is_active=True,
        )
        zone = DeliveryZone(name="Test zone", postal_code="T-100")
        recipient = Recipient(
            first_name="Omar",
            last_name="Test",
            email="recipient@example.com",
            phone="0611111111",
            address="Rabat",
        )
        db.add_all([manager, zone, recipient])
        db.commit()
        db.refresh(manager)
        db.refresh(zone)
        db.refresh(recipient)
        zone_id = zone.id
        recipient_id = recipient.id

    client.post("/auth/register", json=register_payload("sender-one@example.com"))
    first_token = login(client, "sender-one@example.com")
    first_headers = {"Authorization": f"Bearer {first_token}"}

    client.post("/auth/register", json=register_payload("sender-two@example.com"))
    second_token = login(client, "sender-two@example.com")
    second_headers = {"Authorization": f"Bearer {second_token}"}
    manager_headers = {"Authorization": f"Bearer {login(client, manager_email, 'manager-password-123')}"}

    driver_response = client.post(
        "/drivers",
        headers=manager_headers,
        json={
            "first_name": "Yassine",
            "last_name": "Driver",
            "email": "driver@example.com",
            "password": "driver-password-123",
            "phone": "0622222222",
            "vehicle": "Van",
            "assigned_zone_id": zone_id,
        },
    )
    assert driver_response.status_code == 201
    driver_token = login(client, "driver@example.com", "driver-password-123")
    driver_headers = {"Authorization": f"Bearer {driver_token}"}

    with SessionLocal() as db:
        first_sender = db.query(Sender).filter_by(email="sender-one@example.com").one()
        first_sender_id = first_sender.id

    parcel_response = client.post(
        "/parcels",
        headers=first_headers,
        json={
            "description": "Test parcel",
            "weight": "2.50",
            "destination_city": "Casablanca",
            "sender_id": 999999,
            "recipient_id": recipient_id,
            "zone_id": zone_id,
        },
    )
    assert parcel_response.status_code == 201
    parcel = parcel_response.json()
    assert parcel["sender_id"] == first_sender_id
    parcel_id = parcel["id"]

    second_parcel = client.post(
        "/parcels",
        headers=first_headers,
        json={
            "description": "Second test parcel",
            "weight": "1.00",
            "destination_city": "Rabat",
            "sender_id": first_sender_id,
            "recipient_id": recipient_id,
            "zone_id": zone_id,
        },
    )
    assert second_parcel.status_code == 201

    assert client.get(f"/parcels/{parcel_id}", headers=first_headers).status_code == 200
    assert client.get(f"/parcels/{parcel_id}", headers=second_headers).status_code == 403
    parcel_page = client.get("/parcels?page=1&page_size=1", headers=first_headers).json()
    assert parcel_page["total"] == 2
    assert len(parcel_page["items"]) == 1
    filtered_page = client.get("/parcels?city=Casablanca", headers=first_headers).json()
    assert filtered_page["total"] == 1
    assert client.get("/parcels", headers=second_headers).json()["total"] == 0

    assign_response = client.put(
        f"/parcels/{parcel_id}/driver",
        headers=manager_headers,
        json={"driver_id": driver_response.json()["id"]},
    )
    assert assign_response.status_code == 200
    status_response = client.patch(
        f"/parcels/{parcel_id}/status",
        headers=driver_headers,
        json={"status": ParcelStatus.COLLECTED.value},
    )
    assert status_response.status_code == 200
    assert status_response.json()["status"] == ParcelStatus.COLLECTED.value

    public_response = client.get(f"/public/colis/{parcel_id}/statut")
    assert public_response.status_code == 200
    assert set(public_response.json()) == {"status", "last_updated_at", "destination_city"}
    assert public_response.json()["status"] == ParcelStatus.COLLECTED.value
    assert client.get(f"/parcels/{parcel_id}/history", headers=first_headers).status_code == 200

