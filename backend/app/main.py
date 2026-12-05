from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database import engine
from app.routers import customers, drivers, jobs, vehicles
from app.services.dispatch import DispatchError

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

@app.exception_handler(DispatchError)
async def dispatch_error_handler(request: Request, exc: DispatchError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})