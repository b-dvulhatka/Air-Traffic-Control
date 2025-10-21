from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

# Create all database tables (if they don't exist)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ATC Flight Plan Service",
    description="Manages flight plans for the ATC simulator."
)

@app.post("/flight_plans/", response_model=schemas.FlightPlanRead, status_code=201)
def create_new_flight_plan(flight_plan: schemas.FlightPlanCreate, db: Session = Depends(get_db)):
    """
    Create a new flight plan in the database.
    This simulates filing a flight plan before a flight.
    """
    db_flight_plan = crud.get_flight_plan_by_callsign(db, callsign=flight_plan.callsign)
    if db_flight_plan:
        raise HTTPException(status_code=400, detail="Callsign already registered")
    return crud.create_flight_plan(db=db, flight_plan=flight_plan)

@app.get("/flight_plans/active/", response_model=List[schemas.FlightPlanRead])
def get_active_flights(db: Session = Depends(get_db)):
    """
    Get all flight plans that are currently marked as 'active'.
    The simulation service will use this endpoint (or query the DB directly).
    """
    return crud.get_active_flight_plans(db)