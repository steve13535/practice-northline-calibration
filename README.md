# Northline Calibration

The workshop register used by the service desk and calibration bench. Jobs follow customer instruments through intake and testing. The bench can record its signed paper worksheet reference against a visit.

With Python 3.12 and PostgreSQL 16, install requirements.txt, set DATABASE_URL, run `alembic upgrade head` and `python -m northline.cli seed`. Use `uvicorn northline.main:app` to serve the API. Staff can issue a local key with `python -m northline.cli token desk`.

Technicians may submit ordered readings or a worksheet reference. A supervisor releases the result into the certificate register. Older paper visits remain available in the workshop history.
