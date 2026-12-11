import hashlib
import secrets
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from northline.config import get_session
from northline.models import Staff

DB = Annotated[Session, Depends(get_session)]
bearer = HTTPBearer(auto_error=False, description="Paste the staff token printed by the local CLI.")


def digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def issue_token(person: Staff) -> str:
    token = secrets.token_urlsafe(32)
    person.token_digest = digest(token)
    return token


def current_staff(
    db: DB,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> Staff:
    person = None
    if credentials and credentials.scheme.lower() == "bearer":
        person = db.scalar(
            select(Staff).where(Staff.token_digest == digest(credentials.credentials))
        )
    if person is None:
        raise HTTPException(
            401, "A valid staff token is required.", headers={"WWW-Authenticate": "Bearer"}
        )
    return person


Actor = Annotated[Staff, Depends(current_staff)]


def role(*allowed: str):
    def check(actor: Actor) -> Staff:
        if actor.role not in allowed:
            raise HTTPException(403, "Your role cannot perform this action.")
        return actor

    return check


Desk = Annotated[Staff, Depends(role("desk"))]
Technician = Annotated[Staff, Depends(role("technician"))]
Supervisor = Annotated[Staff, Depends(role("supervisor"))]
