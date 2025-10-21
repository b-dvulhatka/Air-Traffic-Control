# Air Traffic Control Simulator (ATC)

A minimal, end-to-end Air Traffic Control simulation showcasing a service-oriented architecture:

- Flight Plan API (FastAPI + PostgreSQL) to create and manage flight plans
- Simulation Worker that reads active flight plans and publishes live aircraft positions (PostgreSQL + Redis Pub/Sub)
- Monitor Service that subscribes to live positions and prints a simple "radar" view (Redis Pub/Sub)

This project is intended as a learning/demo environment for building small, decoupled services with Python, FastAPI, SQLAlchemy, PostgreSQL, and Redis.

## Architecture

Components:

- flight_plan_service (FastAPI)
  - REST API to create and list flight plans
  - SQLAlchemy models for persistent storage
  - Connects to PostgreSQL
- simulation_service (Python worker)
  - Periodically fetches active flight plans from PostgreSQL
  - Simulates aircraft climb and position drift
  - Publishes JSON position updates on a Redis Pub/Sub channel (atc_positions)
- monitor_service (Python subscriber)
  - Subscribes to the same Redis channel
  - Prints a simple radar-like output in the console

Backing services are provisioned via Docker Compose:

- PostgreSQL 15 (port 5433 on host)
- Redis 7 (port 6379 on host)

## Repository layout

- docker-compose.yml — PostgreSQL and Redis services
- requirements.txt — Python dependencies for all services
- flight_plan_service/app/
  - main.py — FastAPI app with endpoints
  - models.py — SQLAlchemy models
  - schemas.py — Pydantic schemas
  - crud.py — DB operations
  - database.py — DB engine/session setup
- simulation_service/simulator.py — Simulation worker
- monitor_service/monitor.py — Redis subscriber ("radar")

## Prerequisites

- Python 3.10+
- Docker and Docker Compose
- Windows/macOS/Linux shell (examples use Windows-friendly ports/hosts)

## Quick start

1) Start backing services with Docker

- This will start PostgreSQL and Redis in the background and create named volumes for persistence.

```
docker compose up -d
```

2) Create and activate a virtual environment (recommended)

```
python -m venv .venv
.\.venv\Scripts\activate
```

3) Install dependencies

```
pip install -r requirements.txt
```

4) Run the Flight Plan API

- By default the API binds to http://127.0.0.1:8000
- The DB URL used by the service is configured in flight_plan_service/app/database.py

```
uvicorn flight_plan_service.app.main:app --reload
```

5) File a flight plan (example)

- Use curl, HTTPie, or your browser (Swagger UI at /docs) to create a plan.

Request:
```
POST http://127.0.0.1:8000/flight_plans/
Content-Type: application/json

{
  "callsign": "AZU1234",
  "origin": "SBGR",
  "destination": "SBRJ",
  "planned_altitude": 32000
}
```

6) Run the Simulation Service

- Reads active flight plans from PostgreSQL and publishes positions to Redis every 5 seconds.

```
python simulation_service/simulator.py
```

7) Run the Monitor Service (Radar)

- Subscribes to the same Redis channel and prints updates.

```
python monitor_service/monitor.py
```

You should see output similar to:
```
[Simulator] Published update for AZU1234: {"callsign": "AZU1234", "lat": -23.5, ...}
[Radar] > AZU1234 | ALT: 1000ft | POS: (-23.5, -46.6)
```

## Configuration

Environment/connection settings are currently hard-coded for simplicity. Adjust as needed:

- flight_plan_service/app/database.py
  - SQLALCHEMY_DATABASE_URL: postgresql://atc_user:atc_password@127.0.0.1:5433/atc_db
- simulation_service/simulator.py
  - POSTGRES_URL: postgresql://atc_user:atc_password@127.0.0.1:5433/atc_db
  - REDIS_HOST: 127.0.0.1
  - REDIS_PORT: 6379
  - POSITION_CHANNEL: atc_positions
  - SIMULATION_TICK_RATE_SECONDS: 5
- monitor_service/monitor.py
  - REDIS_HOST: localhost
  - REDIS_PORT: 6379
  - POSITION_CHANNEL: atc_positions

Tip: For production-like setups, migrate these to environment variables using pydantic-settings or os.environ.

## API overview (Flight Plan Service)

- POST /flight_plans/
  - Creates a new flight plan
  - Body: FlightPlanCreate
  - Response: FlightPlanRead
  - 400 if callsign already exists

- GET /flight_plans/active/
  - Returns a list of currently active flight plans
  - Response: List[FlightPlanRead]

Open the interactive API docs at:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Development notes

- SQLAlchemy models are auto-created on app startup via models.Base.metadata.create_all.
- The simulation uses a simple deterministic update: +1000 ft per tick until reaching planned_altitude, with small lat/lon drift.
- Data flow:
  1. Create flight plan (FastAPI -> Postgres)
  2. Simulator fetches active plans (Postgres)
  3. Simulator publishes JSON updates (Redis channel)
  4. Monitor prints updates (Redis subscriber)

## Testing

- A tests/ folder exists under flight_plan_service/ for future API tests. Add your pytest tests there.
- To manually test end-to-end, follow Quick start steps 4–7.

## Troubleshooting

- Docker services not reachable
  - Ensure ports are free: 5433 (PostgreSQL), 6379 (Redis)
  - Run: `docker compose ps` and `docker compose logs -f`
- Database connection errors
  - Confirm the URL in database.py and simulator.py matches your docker-compose ports
  - Verify containers are up and healthy
- Redis subscription shows no messages
  - Confirm the simulator is running and publishing to POSITION_CHANNEL
  - Ensure monitor and simulator channels match (both set to atc_positions)
- Uvicorn fails to start
  - Check that requirements are installed and your virtual environment is active

## License

MIT License. Use freely for learning and experimentation.
