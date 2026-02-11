from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case
from .database import engine, Base, SessionLocal
from . import models
from datetime import datetime, timedelta
from calendar import monthrange
#code for initialising db tables



app = FastAPI(title="Building Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "API works"}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/buildings")
def get_buildings(db: Session = Depends(get_db)):
    try:
        buildings = db.query(models.Building).all()
        return buildings
    except Exception as e:
        print(f"Database Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/api/readings2")
def get_readings2(building_id: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Reading)
    if building_id and building_id != "all":
        
        query = query.join(models.Meter).filter(models.Meter.building_id == building_id)

    return query.all()


@app.get("/api/readings")
def get_readings(
    selected_date: str, 
    range_type: str, 
    building_id: str = "all",
    meter_type: str = "Electricity",
    db: Session = Depends(get_db)
):
    """Get energy readings for a specific building, date range and meter type"""

    base_date = datetime.strptime(selected_date, "%Y-%m-%d")

    # Time logic 
    if range_type == "day":
        start_dt = base_date.replace(hour=0, minute=0, second=0)
        end_dt = start_dt + timedelta(days=1)
    elif range_type == "month":
        start_dt = base_date.replace(day=1, hour=0, minute=0, second=0)
        _, last_day = monthrange(base_date.year, base_date.month)
        end_dt = start_dt.replace(day=last_day) + timedelta(days=1)
    elif range_type == "year":
        start_dt = base_date.replace(month=1, day=1, hour=0, minute=0, second=0)
        end_dt = start_dt.replace(year=base_date.year + 1)

    query = db.query(models.Reading).join(models.Meter)

    query = query.filter(
        models.Reading.timestamp >= start_dt,
        models.Reading.timestamp < end_dt,
        models.Meter.meter_type == meter_type  # Filter by type here
    )

    if building_id and building_id != "all":
        query = query.filter(models.Meter.building_id == building_id)

    return query.all()

@app.get("/api/top-consumers")
def get_top_consumers(
    selected_date: str,
    range_type: str,
    meter_type: str,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get top 10 buildings by consumption for a given time range and meter type"""
    
    base_date = datetime.strptime(selected_date, "%Y-%m-%d")

    # Time logic (this part is fine)
    if range_type == "day":
        start_dt = base_date.replace(hour=0, minute=0, second=0)
        end_dt = start_dt + timedelta(days=1)
    elif range_type == "month":
        start_dt = base_date.replace(day=1, hour=0, minute=0, second=0)
        _, last_day = monthrange(base_date.year, base_date.month)
        end_dt = start_dt.replace(day=last_day) + timedelta(days=1)
    elif range_type == "year":
        start_dt = base_date.replace(month=1, day=1, hour=0, minute=0, second=0)
        end_dt = start_dt.replace(year=base_date.year + 1)

    query = (
        db.query(
            models.Building.id.label("building_id"),
            models.Building.name.label("building_name"),

            func.sum(
                case(
                    (models.Meter.meter_type == "Electric", models.Reading.value),
                    else_=0,
                )
            ).label("electricity_consumption"),

            func.sum(
                case(
                    (models.Meter.meter_type == "Heat", models.Reading.value),
                    else_=0,
                )
            ).label("heat_consumption"),
        )
        .join(models.Meter, models.Meter.building_id == models.Building.id)
        .join(models.Reading, models.Reading.meter_id == models.Meter.id)
        .filter(
            models.Reading.timestamp >= start_dt,
            models.Reading.timestamp < end_dt,
        )
        .group_by(models.Building.id, models.Building.name)
    )

    if meter_type == "Electric":
        query = query.order_by(desc("electricity_consumption"))
    elif meter_type == "Heat":
        query = query.order_by(desc("heat_consumption"))

    query = query.limit(limit)
    results = query.all()

    return [
    {
        "rank": idx + 1,
        "building_id": r.building_id,
        "building_name": r.building_name,
        "electricity_consumption": round(r.electricity_consumption or 0, 2),
        "heat_consumption": round(r.heat_consumption or 0, 2),
    }
    for idx, r in enumerate(results)
    ]
