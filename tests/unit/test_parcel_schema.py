import pytest
from pydantic import ValidationError

from app.features.parcels.schemas import ParcelCreate


def test_parcel_rejects_zero_weight():
    with pytest.raises(ValidationError):
        ParcelCreate(
            description="Livres",
            weight=0,
            destination_city="Casablanca",
            sender_id=1,
            recipient_id=1,
            zone_id=1,
        )