import time
import redis
import json
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# --- Configuration ---
POSTGRES_URL = "postgresql://atc_user:atc_password@127.0.0.1:5433/atc_db" 
REDIS_HOST = "127.0.0.1"
REDIS_PORT = 6379
SIMULATION_TICK_RATE_SECONDS = 5  
POSITION_CHANNEL = "atc_positions" 

# --- Database Setup (Read-only for this service) ---
engine = create_engine(POSTGRES_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- Redis Setup ---
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# This dictionary will store the *live state* of all flights
live_flights_state = {}

def fetch_active_flights_from_db():
    """
    Reads active flight plans from the PostgreSQL database using raw SQL.
    """
    db = SessionLocal()
    try:
        sql_query = text("SELECT callsign, planned_altitude FROM flight_plans WHERE is_active = TRUE")

        result = db.execute(sql_query)

        active_plans = result.all() 

        for plan in active_plans:
            
            if plan.callsign not in live_flights_state:
                
                print(f"[Simulator] New flight detected: {plan.callsign}")
                live_flights_state[plan.callsign] = {
                    "callsign": plan.callsign,
                    "current_altitude": 0, 
                    "target_altitude": plan.planned_altitude,
                    "lat": -23.55, 
                    "lon": -46.63
                }
    finally:
        db.close()

def simulate_tick():
    """
    The core simulation logic.
    It updates the state of each flight and publishes the update.
    """
    print(f"\n--- Simulation Tick (Running {len(live_flights_state)} flights) ---")
    
    # We must iterate over a copy, as we may modify the dict
    for callsign, state in list(live_flights_state.items()):
        
        # --- Simple Simulation Logic ---
        # 1. Simulate climbing
        if state["current_altitude"] < state["target_altitude"]:
            state["current_altitude"] += 1000 # Climb 1000ft per tick
        
        # 2. Simulate moving (simple drift)
        state["lat"] += 0.05
        state["lon"] -= 0.05
        # --- End Simple Logic ---
        
        position_report = {
            "callsign": state["callsign"],
            "lat": round(state["lat"], 4),
            "lon": round(state["lon"], 4),
            "altitude": state["current_altitude"],
            "timestamp": time.time()
        }
        
        # Convert to JSON string
        message = json.dumps(position_report)
        
        r.publish(POSITION_CHANNEL, message)
        
        print(f"[Simulator] Published update for {callsign}: {message}")

def main_loop():
    """
    The main entry point for the simulation worker.
    """
    print("--- ATC Simulation Service Started ---")
    print(f"Connecting to Redis at {REDIS_HOST}:{REDIS_PORT}")
    print(f"Connecting to Postgres at {POSTGRES_URL}")
    print(f"Publishing to channel: {POSITION_CHANNEL}")
    
    while True:
        # 1. Check database for new flights
        fetch_active_flights_from_db()
        
        # 2. Run one simulation "tick"
        simulate_tick()
        
        # 3. Wait for the next tick
        time.sleep(SIMULATION_TICK_RATE_SECONDS)

if __name__ == "__main__":
    main_loop()