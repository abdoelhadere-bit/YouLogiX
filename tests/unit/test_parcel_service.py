from types import SimpleNamespace

import pytest
from app.core.errors import ConflictError
from app.features.parcels import service
from app.features.parcels.model import ParcelStatus
from app.features.parcels.schemas import ParcelStatusUpdate
from app.features.auth.model import Role

def test_cannot_skip_status(monkeypatch):
    parcel = SimpleNamespace(id=1, status=ParcelStatus.CREATED)

    update_calls = []

    def fake_get_parcel(db, parcel_id):
        return parcel

    def fake_update_status(db, parcel, new_status):
        update_calls.append(new_status)
        return parcel

    monkeypatch.setattr(service.repository, "get_parcel", fake_get_parcel)
    monkeypatch.setattr(service.repository, "update_status", fake_update_status)

    with pytest.raises(ConflictError):
        service.change_status(
            db=None,
            parcel_id=1,
            data=ParcelStatusUpdate(status=ParcelStatus.IN_TRANSIT),
            current_user=SimpleNamespace(id=1, role=Role.GESTIONNAIRE),
        )

    assert update_calls == []