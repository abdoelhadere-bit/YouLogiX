from fastapi import Depends, FastAPI
from pydantic import BaseModel
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.features.zones.router import router as zones_router

class ParcelCreate(BaseModel):
    description: str
    weight: float

parcels = []


app = FastAPI(
    title="YouExpress API",
    description="API for managing parcel deliveries in Morocco",
    version="1.0.0"
)
app.include_router(zones_router)

@app.post("/health", status_code=201)
def create_parcel(parcel: ParcelCreate):
    
    newParcel = parcel.model_dump()
    newParcel['id'] = len(parcels) + 1
    
    parcels.append(newParcel)
    return newParcel


@app.get("/")
def root():
    return {"message": "Welcome to YouExpress API"}


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}

@app.get("/parcels")
def get_parcels():
    return parcels

@app.get("/parcels/{parcel_id}")
def get_parcel(parcel_id: int):

    for parcel in  parcels:
        if parcel['id'] == parcel_id: 
            return parcel
    
    raise HTTPException(status_code=404, detail="Parcel not found")


@app.put("/parcels/{parcel_id}")
def update_parcel(parcel_id: int, update_parcel: ParcelCreate):

    for parcel in parcels:
        if parcel['id'] == parcel_id:
            parcel.update(update_parcel.model_dump())
            return parcel

    raise HTTPException(status_code=404, detail='Percel not found')


@app.delete("/parcels/{parcel_id}")
def delete_parcel(parcel_id: int):
    for parcel in parcels:
        if parcel['id'] == parcel_id:
            parcels.remove(parcel)
            return {"status":"Parcel deleted successfully"}
    
    raise HTTPException(status_code=404, detail='Percel not found')
