from sqlalchemy import Column, Integer, String, Float, Boolean
from .database import Base

class FlightPlan(Base):
    __tablename__ = "flight_plans"

    id = Column(Integer, primary_key=True, index=True)
    callsign = Column(String, unique=True, index=True, nullable=False)
    origin = Column(String, nullable=False)       
    destination = Column(String, nullable=False)  
    planned_altitude = Column(Integer, default=30000) 
    
    is_active = Column(Boolean, default=False)