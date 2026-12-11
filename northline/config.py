import os
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session


def database_url() -> str:
    try:
        return os.environ["DATABASE_URL"]
    except KeyError as exc:
        raise RuntimeError("Set DATABASE_URL or run the service with Docker Compose.") from exc


@lru_cache
def engine() -> Engine:
    return create_engine(database_url(), pool_pre_ping=True)


def get_session():
    with Session(engine(), expire_on_commit=False) as session:
        yield session
