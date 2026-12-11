# Northline Calibration

Northline is the staff API for an instrument calibration workshop. The service desk books customer equipment into the register, technicians record the work and a supervisor issues certificates. The same instrument can return for many visits.

**New to the team?** Start the service below, then read the [first-day brief](docs/first-day.md).

## Start a local workshop

Use Docker with Compose v2. Run these commands from the directory containing `compose.yaml`. They work in PowerShell and a POSIX shell.

```sh
docker compose up --build -d --wait
docker compose exec api python -m northline.cli seed
docker compose exec api python -m northline.cli token desk
```

The API applies the database migrations during startup. The seed command loads fictitious customers, instruments and jobs in different stages. You can run it again after working in the register. The last command prints a local bearer token. Issuing another token for the same login replaces its previous one.

1. Open [the API docs](http://127.0.0.1:8080/docs) and click **Authorize**.
2. Paste the desk token into the bearer field. The field expects the token value alone.
3. Try `GET /api/v1/queues/bench`. A fresh workshop has four entries. Copy a job ID into `GET /api/v1/jobs/{job_id}/events` to see its history.

An unauthenticated [readiness check](http://127.0.0.1:8080/health/ready) returns `{"status":"ready"}` when the API can reach PostgreSQL. The [OpenAPI document](http://127.0.0.1:8080/openapi.json) is served locally. The interactive docs load their browser assets from a CDN. A terminal or local API client can call every endpoint directly.

`desk`, `bench` and `release` are the demo staff logins. Run the token command for the role whose work you are doing. Keep tokens out of commits and PR descriptions.

## Local configuration

Compose binds the API to your loopback interface on port 8080. Its PostgreSQL 16 service is on the internal Compose network and stores the register in a named volume. The local database values in Compose are development defaults. Staff tokens are generated on your machine.

To use a different port or log level, copy `.env.example` to `.env` and edit its values. `docker compose down` stops the services and retains your workshop. Run `docker compose up --build -d --wait` after source changes to rebuild and restart the API.

## Run the checks

```sh
docker compose --profile test run --build --rm test
```

The test profile uses its own PostgreSQL service. It migrates the test database, checks that migrations match the models, runs Ruff and executes pytest. Tests use rolled-back transactions. For a failed startup, `docker compose ps -a` and `docker compose logs api db` show which service needs attention.

### Native Python development

Use Python 3.12 and PostgreSQL 16. In a virtual environment, install both dependency sets with `python -m pip install -r requirements.txt -r requirements-dev.txt`. Start an empty local PostgreSQL database for the workshop and a separate one for tests. Set `DATABASE_URL` to a SQLAlchemy psycopg URL for the workshop, such as `postgresql+psycopg://localhost/northline` if your local PostgreSQL role can connect without a password.

```sh
alembic upgrade head
python -m northline.cli seed
python -m northline.cli token desk
uvicorn northline.main:app --host 127.0.0.1 --port 8080
```

For the test run, set both `DATABASE_URL` and `TEST_DATABASE_URL` to the disposable test database in a second terminal. Run the following from the repository root.

```sh
alembic upgrade head
alembic check
ruff check .
ruff format --check .
python -m pytest -q
```

Dependency inputs are in the two `.in` files. The corresponding `.txt` files pin the resolved versions. When updating dependencies, compile the runtime set first and then the development set so the test tools respect the runtime pins.

```sh
uv pip compile --python-version 3.12 --universal --no-header --no-annotate -o requirements.txt requirements.in
uv pip compile --python-version 3.12 --universal --no-header --no-annotate -o requirements-dev.txt requirements-dev.in
```

## Team conventions

Use one branch per ticket and open a PR against `main`. Include the observed behaviour, the change in behaviour and the checks you ran. Schema changes travel with their Alembic revisions. See the [bench notes](docs/bench-notes.md) for terminology used on job sheets and certificates.
