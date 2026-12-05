# Inventra Architecture

## Principles

Inventra uses a small layered architecture for a local Windows desktop application. It avoids an unnecessary web service and ORM; SQLite access currently uses Python's standard library.

## Implemented structure

```text
Inventra/
|-- requirements.txt
|-- requirements-dev.txt
|-- README.md
|-- docs/
|-- inventra/
|   |-- __main__.py
|   |-- app/                  # startup and dependency wiring
|   |-- config/               # stable application-data paths
|   |-- domain/               # initial entities and domain errors
|   |-- application/          # service boundary and repository protocols
|   |-- infrastructure/
|   |   |-- database/         # SQLite manager and SQL migrations
|   |   `-- repositories/     # SQLite repository adapters
|   `-- presentation/         # reserved PySide6 windows/pages/widgets
`-- tests/
    |-- unit/
    `-- integration/
```

The presentation package includes the implemented PySide6 application shell and database-backed dashboard.
Master-data and transaction screens beyond the overview remain clearly marked as placeholders.

## Layers and dependencies

### Presentation

Reserved for PySide6 windows, pages, widgets, dialogs, resources, and the centralized Forest theme.
UI modules call application services rather than SQLite directly. Phase 3 implements a persistent
sidebar/top bar shell and a `QStackedWidget` navigation mechanism. Page implementations remain
separate and placeholder modules are clearly identified.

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

The current startup path is `inventra.__main__ -> app.main -> app.bootstrap -> DatabaseManager.initialize`.
No UI exists and no database handle is exposed to presentation code.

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

Database initialization and migration failures are logged and surfaced. Repository constraint failures are translated to explicit domain/persistence errors. The application uses Python's standard logging and a rotating file under the application data directory. UI-facing error presentation will be defined with the future UI.

## Future hybrid architecture

The implemented desktop foundation is prepared for later API-backed clients:

1. **Desktop client:** PySide6 remains the local presentation shell. Application services are UI-independent and repository-backed.
2. **Central backend:** A future FastAPI service will own shared business rules, authentication, authorization, validation, and transaction workflows.
3. **Database:** SQLite remains the current local database. A future PostgreSQL deployment will support shared, multi-user inventory data.
4. **Web and mobile clients:** A later React TypeScript PWA may serve browser and installable mobile experiences.
5. **Browser access:** React will communicate with the future API and not read the desktop SQLite file directly.
6. **Mobile installation:** The PWA may support stock lookup and approved inventory workflows after synchronization and authentication are defined.
7. **Synchronization:** The future design requires central records, audit-friendly immutable movements, conflict detection, and transaction-safe API operations.
8. **SQLite migration:** Stable domain identifiers and repository protocols allow repository adapters to move to an API while preserving application service contracts.
9. **Security:** The future backend must define users, roles, permissions, credential handling, and API authorization.
10. **API boundaries:** Proposed boundaries include catalog, supplier, inventory movement, purchasing, sales, reporting, and configuration operations.

No FastAPI, React PWA, native mobile application, synchronization service, or remote database is implemented in Phase 3.

## Dependencies

- Runtime: PySide6, pinned in `requirements.txt`; the Phase 3 application shell is implemented.
- Persistence: Python standard-library `sqlite3`.
- Development/testing: pytest, pinned in `requirements-dev.txt`.

The environment had SQLAlchemy installed during Phase 1, but the project does not use or depend on it.
