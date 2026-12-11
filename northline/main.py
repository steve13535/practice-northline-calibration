import logging
import os

from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from northline.api import catalogue, jobs, planning, quality
from northline.config import engine

logging.basicConfig(level=os.getenv("NORTHLINE_LOG_LEVEL", "INFO").upper())
app = FastAPI(title="Northline Calibration", version="1.1.0")
app.include_router(catalogue.router, prefix="/api/v1")
app.include_router(jobs.router, prefix="/api/v1")
app.include_router(quality.router, prefix="/api/v1")
app.include_router(planning.router, prefix="/api/v1")


@app.get("/health/live", tags=["Operations"])
def live():
    return {"status": "up"}


@app.get("/health/ready", tags=["Operations"])
def ready():
    try:
        with engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(503, "Database unavailable.") from exc
    return {"status": "ready"}
