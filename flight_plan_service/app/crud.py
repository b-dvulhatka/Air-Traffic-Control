from sqlalchemy.orm import Session
from . import models, schemas

def get_flight_plan_by_callsign(db: Session, callsign: str):
    return db.query(models.FlightPlan).filter(models.FlightPlan.callsign == callsign).first()

def get_active_flight_plans(db: Session):
    return db.query(models.FlightPlan).filter(models.FlightPlan.is_active == True).all()

def create_flight_plan(db: Session, flight_plan: schemas.FlightPlanCreate):
    db_flight_plan = models.FlightPlan(
        callsign=flight_plan.callsign,
        origin=flight_plan.origin,
        destination=flight_plan.destination,
        planned_altitude=flight_plan.planned_altitude,
        is_active=True 
    )
    db.add(db_flight_plan)
    db.commit()
    db.refresh(db_flight_plan)
    return db_flight_plan