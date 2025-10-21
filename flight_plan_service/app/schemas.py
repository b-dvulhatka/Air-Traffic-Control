from pydantic import BaseModel

class FlightPlanBase(BaseModel):
    callsign: str
    origin: str
    destination: str
    planned_altitude: int

class FlightPlanCreate(FlightPlanBase):
    pass

class FlightPlanRead(FlightPlanBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True 