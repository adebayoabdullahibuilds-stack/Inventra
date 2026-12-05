# Inventra Technical Audit

**Updated:** 2026-12-05, Phase 3 mobile dashboard extension
**Repository:** adebayoabdullahibuilds-stack/Inventra
**Initial baseline:** `9aefe2e`

## Executive assessment

Phase 1 verified a documentation-only repository. Phase 2 added the first application foundation; no existing application functionality was migrated. The repository now has startup/bootstrap, configuration, domain/application boundaries, SQLite persistence and migration support, six initial schema tables, repository implementations, and isolated integration tests.

## Phase 1 baseline

At the initial audit, only `.gitignore` and `README.md` were tracked. There was no application source, database, schema, UI, service, test suite, or dependency manifest. PySide6 6.12.0 and pytest 9.2.0 were present globally; those installations were not reproducible project dependencies at that time.

## Current implementation

| Area | Phase 2 status | Evidence |
|---|---|---|
| Entry point | Implemented | `python -m inventra` |
| Configuration | Implemented | `%LOCALAPPDATA%\Inventra` and `INVENTRA_DATA_DIR` |
| Logging | Implemented | Rotating log in application data |
| SQLite lifecycle | Implemented | Managed connections and transaction context |
| Migrations | Implemented | Ordered SQL files and `PRAGMA user_version` |
| Schema | Implemented baseline | Six required tables and indexes |
| Foreign keys | Enabled and tested | Per-connection pragma and violation test |
| Repositories | Partial foundation | Category/product create and product lookup |
| Service boundary | Demonstrated | `CatalogService`, protocol-based repositories |
| PySide6 UI | Implemented shell | Main window, navigation, dashboard, placeholders, and reusable widgets |
| Mobile PWA | Implemented foundation | Responsive read-only dashboard; API data is not cached |
| Development API | Implemented foundation | Token-protected dashboard endpoint; loopback by default |
| Purchase/sales workflows | Not implemented | Schema only for purchase-order storage |
| Stock workflows | Not implemented | Immutable movement ledger schema only |
| Valuation/reporting | Not implemented | Requirements remain outstanding |
| Automated tests | Implemented baseline | Temporary SQLite integration tests |
| Packaging | Not implemented | No installer/build configuration |

## Database design and integrity

- Categories, products, suppliers, purchase orders, purchase order items, and inventory movements are created by migration 0001.
- Money and quantities are stored as checked SQLite integers, not floating-point values.
- Product SKU and category name are unique case-insensitively.
- Foreign keys are enabled on every managed connection, and transaction-referenced rows use restrictive deletes.
- Movement rows cannot be updated or deleted.
- A linked movement/purchase-order item must reference the same product.
- The database has no stock balance table and no artificial stock seed.
- No service currently posts purchases, sales, or inventory movements. The atomic relationship between a future posted operation and its movement must be implemented in that workflow.
- Currency exponent/rounding and quantity-unit policy are provisional and require approval before accounting/stock workflows.
- The local API is not a shared production backend. LAN access requires explicit HTTPS, bearer token, and exact CORS configuration.
- The PWA caches static shell assets only. It cannot show inventory data offline and offers no mutation workflow.

See [DATABASE_DESIGN.md](DATABASE_DESIGN.md) for exact schema and open decisions.

## Dependencies and environment

- Runtime manifest: `PySide6==6.12.0`.
- Optional local API manifest: `requirements-web.txt` (FastAPI/Uvicorn).
- Development manifest: runtime and API requirements plus pytest/HTTPX.
- PWA dependencies and exact resolved versions: `web/package-lock.json`.
- Persistence uses stdlib `sqlite3`; no ORM or migration package is required.
- Python 3.12 is the documented baseline.
- `.env` is not used. `INVENTRA_DATA_DIR` is optional and is read from the process environment.

Dependency versions are pinned to versions installed in the inspected environment. A fresh `.venv` successfully installed `requirements-dev.txt`, passed the test suite, and initialized the app database.

## Current weaknesses and risks

1. Master-data and transaction workflows remain placeholders; no product, supplier, purchase, or sales CRUD UI exists.
2. Repository coverage is limited to category and product creation and product lookup.
3. Migration 0001 is the only migration; backup/restore and migration recovery policy are not implemented.
4. Product-unit conversion and quantity precision of three decimal places need product approval.
5. Currency minor-unit exponent and display rounding need product approval.
6. Purchase order schema lacks receiving details/workflow; no purchase service exists.
7. Inventory movement ledger has no posting service, balance projection, or audit actor.
8. No CI, linting, packaging, installer, or Windows release smoke tests exist.
9. There is no production deployment model, account-based authentication, authorization, or multi-device synchronization.
10. Requirements are pinned but not hash-locked; deployment-level reproducibility remains to be established.

## Verification

The test suite covers initialization/schema, foreign-key enforcement, duplicate SKU prevention, repository/service operations, commit, rollback, migration failure rollback, migration idempotence, movement integrity, persistence after reopen, dashboard snapshots, main-window navigation, and API authentication/response behavior.

The app must be initialized only against a fresh or approved application data path during tests. Integration tests use pytest temporary directories, not user data.
