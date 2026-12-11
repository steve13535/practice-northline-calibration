from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError


class Missing(HTTPException):
    def __init__(self, resource: str):
        super().__init__(404, f"{resource} was not found.")


class Conflict(HTTPException):
    def __init__(self, detail: str):
        super().__init__(409, detail)


def is_constraint(error: IntegrityError, name: str) -> bool:
    return getattr(getattr(error.orig, "diag", None), "constraint_name", None) == name
