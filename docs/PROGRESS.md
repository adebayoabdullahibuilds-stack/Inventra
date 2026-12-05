# Inventra Progress

**Last updated:** 2026-12-05
**Current phase:** Phase 3 desktop/mobile viewing foundation; core business workflows remain planned

## Phase 2 completed

- Created the `inventra` Python package and initialization entry point.
- Added settings for stable Windows application-data storage and optional `INVENTRA_DATA_DIR`.
- Added rotating logging and application bootstrap.
- Added SQLite connection lifecycle, per-connection foreign key enforcement, transaction commit/rollback, and migration tracking with `PRAGMA user_version`.
- Created migration 0001 with categories, products, suppliers, purchase orders, purchase order items, and inventory movements.
- Added restrictive foreign keys, unique SKU/category/order constraints, indexes, numeric storage checks, matching movement/order-item validation, and immutable movement triggers.
- Added category/product repository protocols and SQLite adapters, plus a small catalog service boundary.
- Added pinned runtime/development requirements, virtual-environment setup instructions, and updated `.gitignore`.
- Added isolated database integration tests.
- Documented the implemented architecture and schema and preserved prior Phase 1 documents.

## Functional implementation status

| Capability | Status |
|---|---|
| Database initialization and schema migrations | Implemented and tested |
| Category persistence | Basic create operation implemented |
| Product persistence | Basic create and lookup implemented |
| Supplier persistence | Schema only |
| Purchase order persistence | Schema only |
| Inventory movement ledger | Schema only; immutable records |
| Stock balance and posting workflow | Not implemented |
| PySide6 windows/screens/navigation | Implemented shell; master modules remain placeholders |
| Mobile dashboard | Read-only responsive PWA connected through a local development API |
| Mobile offline data | Not supported; static PWA shell only |
| Development/hosting | Local development only; no production hosting |
| Sales, valuation, reporting | Not implemented |
| Backup/restore and installer | Not implemented |

No pre-existing application behavior was migrated. No sample records or stock balances were generated.

## Verification status

- Fresh virtual environment installed `requirements-dev.txt` successfully.
- `python -m pytest`: 22 passed.
- `npm.cmd run build` in `web/`: TypeScript check and PWA production build passed.
- `npm.cmd audit --omit=dev` in `web/`: no production dependency vulnerabilities reported.
- `python -m inventra` initialized a database in a unique temporary data directory.
- Verified schema version 1 and all six requested tables.
- `git diff --check` and Python compile check passed.

The schema design is recorded in [DATABASE_DESIGN.md](DATABASE_DESIGN.md).

## Outstanding decisions and risks

1. Approve currency support, currency exponent, and rounding.
2. Approve quantity precision and product unit/conversion requirements.
3. Define purchase order receiving and partial receipt semantics.
4. Define sales and dispatch requirements before adding their schema.
5. Define users/audit actor requirements, backup/restore, and migration recovery.
6. Select Windows packaging and release targets.

## Next phase

Phase 3 is implemented. Do not begin Phase 4 until this release is approved.

## Phase 3 completed

- Added PySide6 application startup, persistent main window, theme, sidebar, top bar, and stacked page navigation.
- Added reusable Forest design tokens and widget components.
- Added a reusable page framework and clearly labeled placeholder pages.
- Added database-backed dashboard metrics and movement history.
- Kept low-stock and inventory valuation explicitly unavailable because the Phase 2 schema has no reorder levels or stock valuation workflow.
- Added unit coverage for dashboard snapshots and every navigation route.

## Mobile, offline, and development extension

- Added a responsive React/TypeScript PWA dashboard for read-only mobile viewing.
- Added an authenticated dashboard API over the existing application service and SQLite repository.
- API binds to loopback by default; network binding requires a strong token, TLS, and exact CORS origins.
- Desktop remains usable offline with its local SQLite database.
- The PWA caches its static shell only. Inventory responses are not cached and mobile requests require a connection to the API host.
- Development and same-network HTTPS setup are documented. Public/production hosting, multi-user accounts, and synchronization remain out of scope.
