import logging

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import add_error_handlers
from app.features.drivers.router import router as drivers_router
from app.features.parcels.router import router as parcels_router
from app.features.parcels.public_router import router as public_parcels_router
from app.features.recipients.router import router as recipients_router
from app.features.senders.router import router as senders_router
from app.features.support.router import router as support_router
from app.features.zones.router import router as zones_router
from app.features.auth.router import router as auth_router

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="YouLogiX API",
    description="A beginner-friendly API for managing parcel deliveries.",
    version="1.0.0",
)

# Each router contains the endpoints for one part of the logistics system.
for router in (
    auth_router,
    zones_router,
    senders_router,
    recipients_router,
    drivers_router,
    parcels_router,
    public_parcels_router,
    support_router,
):
    app.include_router(router)

add_error_handlers(app)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Welcome to YouLogiX API", "docs": "/docs"}


@app.get("/health", tags=["health"])
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    # A small query confirms that the API can reach PostgreSQL.
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
