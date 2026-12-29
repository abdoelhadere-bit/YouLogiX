from app.features.parcels import repository
from app.features.parcels.model import Parcel, ParcelStatus, ParcelStatusHistory
from app.features.parcels.schemas import ParcelCreate


class FakeDatabase:
    def __init__(self):
        self.items = []
        self.committed = False

    def add(self, item):
        self.items.append(item)

    def flush(self):
        parcel = next(item for item in self.items if isinstance(item, Parcel))
        parcel.id = 31
        parcel.status = ParcelStatus.CREATED

    def commit(self):
        self.committed = True

    def refresh(self, item):
        return None


def test_create_parcel_also_creates_initial_status_history():
    db = FakeDatabase()
    data = ParcelCreate(
        description="Documents",
        weight="1.25",
        destination_city="Rabat",
        sender_id=4,
        recipient_id=8,
        zone_id=3,
    )

    parcel = repository.create_parcel(db, data)

    history = next(item for item in db.items if isinstance(item, ParcelStatusHistory))
    assert parcel.id == 31
    assert history.parcel_id == parcel.id
    assert history.old_status is None
    assert history.new_status == ParcelStatus.CREATED
    assert db.committed
