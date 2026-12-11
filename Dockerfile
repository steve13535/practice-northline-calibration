FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/northline
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --no-create-home northline
COPY alembic.ini .
COPY migrations migrations
COPY northline northline

FROM base AS test
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt && chown northline:northline /srv/northline
COPY tests tests
COPY pyproject.toml .
USER northline
CMD ["python", "-m", "pytest", "-q"]

FROM base AS runtime
USER northline
EXPOSE 8000
CMD ["uvicorn", "northline.main:app", "--host", "0.0.0.0", "--port", "8000"]
