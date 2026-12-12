from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database import engine
from app.deps import require_dispatcher
from app.routers import auth, customers, drivers, jobs, my_jobs, users, vehicles
from app.services.dispatch import DispatchError

app = FastAPI(title="DispatchHub API")


@app.exception_handler(DispatchError)
async def dispatch_error_handler(request: Request, exc: DispatchError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


dispatcher_only = [Depends(require_dispatcher)]

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(my_jobs.router)
app.include_router(customers.router, dependencies=dispatcher_only)
app.include_router(drivers.router, dependencies=dispatcher_only)
app.include_router(vehicles.router, dependencies=dispatcher_only)
app.include_router(jobs.router, dependencies=dispatcher_only)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"database": "ok"}
