from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine
from app.routers import customers, drivers, jobs, vehicles

app = FastAPI(title="DispatchHub API")

app.include_router(customers.router)
app.include_router(drivers.router)
app.include_router(vehicles.router)
app.include_router(jobs.router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"database": "ok"}