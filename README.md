# DispatchHub

[![CI](https://github.com/jaredphilippi17/dispatchhub/actions/workflows/ci.yml/badge.svg)](https://github.com/jaredphilippi17/dispatchhub/actions/workflows/ci.yml)

A full-stack web application for dispatching commercial jobs to drivers and vehicles. Dispatchers create jobs and assign them; drivers log in to see their own work and move it through to delivery.

![Dispatcher job board](docs/screenshots/job-board.png)

## Features

- **Role-based access:** dispatchers manage everything; drivers see only their own jobs and can only mark them en route or delivered.
- **Dispatch rules enforced on the server:** only pending jobs can be assigned, only available drivers can take work, a vehicle can't be on two active jobs, and job status can only move forward through a defined lifecycle.
- **JWT authentication** with Argon2 password hashing.
- **Versioned database schema** using Alembic migrations.
- **Automated tests and CI:** a pytest suite runs against a real PostgreSQL database on every push, alongside frontend lint/type-check/build and a Docker image build.
- **One-command run** with Docker Compose, including demo data.

## Screenshots

| Login | Assigning a job |
| --- | --- |
| ![Login](docs/screenshots/login.png) | ![Assign](docs/screenshots/assign.png) |

| Driver view |
| --- |
| ![Driver view](docs/screenshots/driver-view.png) |

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic |
| Database | PostgreSQL 16 |
| Frontend | React, TypeScript, Vite, React Router |
| Auth | JWT (PyJWT), Argon2 (pwdlib) |
| Infrastructure | Docker, Docker Compose, Nginx |
| Quality | pytest, ESLint, GitHub Actions |

## Quick start

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/jaredphilippi17/dispatchhub.git
cd dispatchhub
```

Create your environment file and set a secret key.

```bash
# macOS / Linux
cp .env.example .env
# Windows PowerShell
Copy-Item .env.example .env
```

Open `.env` and replace the `SECRET_KEY` value with a random string, for example the output of:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Then start everything:

```bash
docker compose -f docker-compose.prod.yml up --build
```

Open **http://localhost:8080**. Migrations and demo data are applied automatically on first start.

### Demo logins

| Role | Email | Password |
| --- | --- | --- |
| Dispatcher | `dispatcher@demo.dev` | `demo-password-123` |
| Driver | `sam@demo.dev` | `demo-password-123` |

These credentials are for local demos only. Set `SEED_DEMO_DATA=false` in `.env` to skip creating them.

To stop: `Ctrl+C`, then `docker compose -f docker-compose.prod.yml down` (add `-v` to also delete the database).

## How it works

```mermaid
flowchart LR
    Browser -->|http :8080| Web
    subgraph compose["Docker Compose"]
        Web["web: Nginx + React build"] -->|"/api/*"| API["api: FastAPI"]
        API --> DB[("PostgreSQL")]
    end
```

### Job lifecycle

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> assigned: assign driver
    pending --> cancelled
    assigned --> pending: unassign
    assigned --> en_route
    assigned --> cancelled
    en_route --> delivered
    en_route --> cancelled
    delivered --> [*]
    cancelled --> [*]
```

Assigning a job marks the driver `on_job`; delivering or cancelling frees them again.

### Data model

```mermaid
erDiagram
    CUSTOMER ||--o{ JOB : places
    DRIVER |o--o{ JOB : "is assigned"
    VEHICLE |o--o{ JOB : "is used for"
    DRIVER |o--o| USER : "has login"
```

### API overview

| Area | Endpoints | Access |
| --- | --- | --- |
| Auth | `POST /auth/login`, `GET /auth/me` | Public / any user |
| Users | `POST /users` | Dispatcher |
| Customers, drivers, vehicles | `POST`, `GET` (list), `GET /{id}` | Dispatcher |
| Jobs | `POST /jobs`, `GET /jobs`, `GET /jobs/{id}` | Dispatcher |
| Dispatch actions | `POST /jobs/{id}/assign`, `/status`, `/unassign` | Dispatcher |
| Driver | `GET /me/jobs`, `POST /me/jobs/{id}/status` | Driver |

Interactive API docs are available at `http://localhost:8000/docs` when running the development setup below.

## Development setup

```bash
docker compose up --build                       # API (:8000) + Postgres, with hot reload
docker compose run --rm api alembic upgrade head
docker compose run --rm api python -m app.create_user you@example.com 'YourPassword'

cd frontend
npm install
npm run dev                                     # http://localhost:5173, proxies /api to :8000
```

### Tests

```bash
docker compose run --rm api pytest -v
```

Tests run against a separate `dispatch_test` PostgreSQL database and exercise the real HTTP API.

## Project structure

```
backend/
  app/
    routers/       HTTP endpoints, one file per resource
    services/      dispatch business rules (assign, status transitions)
    models.py      SQLAlchemy models
    schemas.py     Pydantic request/response schemas
    security.py    password hashing and JWT
    deps.py        auth dependencies (current user, role checks)
  migrations/      Alembic migrations
  tests/           pytest suite
frontend/
  src/             React app (pages, components, API client)
  nginx.conf       production proxy and SPA routing
docker-compose.yml        development stack
docker-compose.prod.yml   production-style stack
.github/workflows/ci.yml  CI pipeline
```

## Design decisions

- **Business rules live in a service layer**, not in the route handlers. The endpoints stay thin, and the rules can be tested and read in one place. The status lifecycle is a plain dictionary of allowed transitions.
- **The server is the authority.** The UI only offers valid actions as a convenience; every rule and every permission is enforced again by the API.
- **Row-level locking** (`SELECT ... FOR UPDATE`) when assigning and changing job status, so two dispatchers can't double-book the same driver at the same moment.
- **Tests run against real PostgreSQL**, not SQLite, so enum handling and locking behave as they do in production.
- **One URL shape in dev and prod:** the browser always calls `/api/...`. Vite proxies it in development and Nginx in the container setup, so the frontend needs no environment-specific configuration or CORS setup.
- **Migrations are checked in CI** by applying them to an empty database.
- **Drivers and user accounts are separate records.** A driver is an operational entity; a login is optional and linked to it.

## Known limitations and next steps

- The access token is stored in `localStorage`, which is simple but readable by any script on the page; httpOnly cookies with refresh tokens would be the next hardening step.
- The job board refreshes after your own actions but doesn't update live; polling or WebSockets would add that.
- No GPS tracking or map view; it would need a real location data source.
- No job history or audit trail of status changes yet.
- Frontend has lint and type-checks in CI but no component tests yet.
- Not deployed; it runs locally with Docker Compose.

## Author

Built by [@jaredphilippi17](https://github.com/jaredphilippi17).