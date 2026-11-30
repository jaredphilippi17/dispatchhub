from fastapi import FastAPI
from sqlalchemy import text

app = FastAPI(title="DispatchHub API")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/health/db")
def health_db():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"database": "ok"}
