import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import get_db
from app.main import app
from app.models.base import Base
from app.features.auth.model import User  # noqa: F401
from app.features.drivers.model import Driver  # noqa: F401
from app.features.parcels.model import Parcel, ParcelStatusHistory  # noqa: F401
from app.features.recipients.model import Recipient  # noqa: F401
from app.features.senders.model import Sender  # noqa: F401
from app.features.zones.model import DeliveryZone  # noqa: F401


@pytest.fixture
def api_client():
    database_url = os.getenv("TEST_DATABASE_URL") or settings.test_database_url
    inferred_url = database_url is None
    if inferred_url:
        base_url = make_url(settings.database_url)
        database_url = base_url.set(database="youlogix_test", port=5433).render_as_string(
            hide_password=False
        )

    database_name = make_url(database_url).database or ""
    if not database_name.endswith("_test"):
        pytest.fail("TEST_DATABASE_URL must point to a database ending in '_test'.")

    engine = create_engine(database_url)
    try:
        with engine.connect():
            pass
    except OperationalError as error:
        engine.dispose()
        if inferred_url:
            pytest.skip("PostgreSQL test database is not reachable on port 5433.")
        raise error

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

    def override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, SessionLocal
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
