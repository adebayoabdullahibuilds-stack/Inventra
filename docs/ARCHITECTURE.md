# Inventra Architecture

## Principles

Inventra currently uses a local Windows desktop application and SQLite. A separate, read-only
development API and React PWA provide mobile dashboard viewing; they do not turn the local SQLite
file into shared multi-user storage.

## Implemented structure

```text
Inventra/
|-- requirements.txt
|-- requirements-web.txt
|-- requirements-dev.txt
|-- README.md
|-- docs/
|-- inventra/
|   |-- __main__.py
|   |-- app/                  # startup and dependency wiring
|   |-- api/                  # token-protected, read-only development API
|   |-- config/               # stable application-data paths
|   |-- domain/               # initial entities and domain errors
|   |-- application/          # service boundary and repository protocols
|   |-- infrastructure/
|   |   |-- database/         # SQLite manager and SQL migrations
|   |   `-- repositories/     # SQLite repository adapters
|   `-- presentation/         # PySide6 windows/pages/widgets
|-- web/                      # responsive React TypeScript PWA dashboard
`-- tests/
    |-- unit/
    `-- integration/
```

The presentation package includes the implemented PySide6 application shell and database-backed
dashboard. The PWA currently provides a read-only mobile dashboard. Master-data and transaction
screens remain clearly marked as placeholders.

## Layers and dependencies

### Presentation

PySide6 windows, pages, widgets, dialogs, resources, and the centralized Forest theme. Desktop UI
modules call application services rather than SQLite directly. The React PWA calls the read-only
dashboard API and has no direct database access or mutation controls.

### Application

`CatalogService` demonstrates a narrow service boundary for creating catalog records. Application repository protocols are independent of SQLite, and services contain no Qt imports.

### Domain

Initial immutable category and product data types and domain exceptions are defined. Complete inventory rules, stock calculations, and movement workflows are not implemented.

### Infrastructure

`DatabaseManager` owns the SQLite connection lifecycle, enables and verifies foreign keys on every connection, provides transaction contexts, and applies versioned SQL migrations tracked with `PRAGMA user_version`. Category and product repository adapters implement the application protocols.

### Configuration and startup

`Settings` resolves a stable data directory under `%LOCALAPPDATA%\Inventra` by default, with `INVENTRA_DATA_DIR` as an explicit override. Bootstrap configures rotating file logging, initializes the database, and returns the database manager.

### Reporting

Not implemented. Add it when reporting requirements are approved.

## Data flow

```text
PySide6 presentation
  -> application service
  -> repository protocol
  -> SQLite repository
  -> DatabaseManager / transaction
  -> SQLite
```

The desktop startup path is
`inventra.__main__ -> app.main -> app.bootstrap -> DatabaseManager.initialize`. The API startup
path is `inventra.api -> bootstrap -> SqliteDashboardRepository -> DashboardService`. The API
returns the same service snapshot used by the desktop dashboard.

```text
React PWA
  -> HTTPS/HTTP local development API (Bearer token, read-only)
  -> DashboardService
  -> DashboardRepository
  -> SQLite
```

The API defaults to `127.0.0.1`. Binding to a non-loopback interface requires a strong development
token, TLS certificate/key, and exact allowed CORS origins.

## Persistence and transaction policy

- Each managed connection has a bounded timeout, row mapping, and enabled foreign keys.
- Read contexts close connections on exit.
- Write contexts use `BEGIN IMMEDIATE`, commit on success, and roll back on exceptions.
- Migrations use sequential SQL files and commit schema changes with their `user_version` update.
- Referenced business records use restrictive foreign keys; deactivate rather than hard-delete.
- Inventory movement rows are immutable in SQLite. Future stock-changing use cases must insert the movement and update any related transaction records in one transaction.
- No on-hand cache or sample stock is created.

See [DATABASE_DESIGN.md](DATABASE_DESIGN.md) for table fields, numeric representation, constraints, and unresolved decisions.

## Error handling and logging

Database initialization and migration failures are logged and surfaced. Repository constraint failures are translated to explicit domain/persistence errors. The application uses Python's standard logging and a rotating file under the application data directory. The PWA displays API connectivity and authorization failures without fabricated data.

## Hybrid architecture readiness

Implemented now:

- The desktop remains an offline-capable single-machine SQLite client.
- The local development API exposes only a read-only dashboard snapshot protected by a bearer token.
- The responsive PWA can be installed from a secure origin and caches its static application shell; dashboard requests are network-only.
- PWA, API, and SQLite integration is for local development and same-network previews only.

Still planned:

- Central FastAPI business services and API authentication/authorization with user and role management.
- PostgreSQL as the shared database, migration strategy, backups, monitoring, and production hosting.
- Mobile writes, offline data storage, conflict resolution, and synchronization.
- Product/supplier workflows, purchase/sales modules, and inventory posting through approved application services.

The development bearer token is not a user account system. Never expose the development API publicly
or use it as a production hosting model. See
[LOCAL_DEVELOPMENT_AND_MOBILE.md](LOCAL_DEVELOPMENT_AND_MOBILE.md).

## Dependencies

- Desktop runtime: PySide6, pinned in `requirements.txt`.
- Optional local API: FastAPI and Uvicorn, pinned in `requirements-web.txt`.
- PWA development: React, TypeScript, Vite, and `vite-plugin-pwa`, locked in `web/package-lock.json`.
- Persistence: Python standard-library `sqlite3`.
- Development/testing: pytest and HTTPX, pinned in `requirements-dev.txt`.

The environment had SQLAlchemy installed during Phase 1, but the project does not use or depend on it.
