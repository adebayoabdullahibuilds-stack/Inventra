# Inventra Implementation Roadmap

This roadmap is limited to verified project state and proposes an implementation sequence. It does not represent features already implemented.

## Phase 1: Audit and development foundation

### Objectives

- Inspect the existing repository.
- Establish project documentation.
- Define architecture and development standards.
- Record actual implementation status.

### Deliverables

- Technical and architecture audits.
- Functional requirements.
- Dependency and risk assessment.
- Development standards.
- Progress baseline.

### Completion criteria

- Repository state is recorded accurately.
- Missing application components are identified.
- Documentation is accessible from the README.
- No unverified feature is marked complete.
- The team has approved the next-phase scope.

**Phase 1 status:** Complete for documentation and audit purposes.

## Phase 2: Technical foundation

**Prerequisite:** Phase 1 audit approval.

### Work

1. Add pinned runtime and development dependency manifests and setup commands.
2. Add the application entry point and bootstrap.
3. Add configuration and standard logging.
4. Add SQLite connection lifecycle and migration bootstrap.
5. Add the initial schema and repository/service boundaries.
6. Add isolated unit/integration tests.

### Completion criteria

- A virtual environment can install declared dependencies.
- `python -m inventra` or the documented entry point starts successfully.
- A SQLite database is created in a documented location.
- The connection is closed correctly.
- Logging is observable.
- Tests cover bootstrap/database behavior.
- No inventory module is considered complete unless it is implemented and tested.

**Phase 2 status:** Foundation implemented; graphical UI and functional inventory modules remain intentionally out of scope.

## Phase 3: Core master data

**Shell status:** The desktop shell, navigation, reusable widgets, database-backed dashboard, and
local-development read-only mobile PWA are implemented. The mobile PWA is not a production client.

### Work

- Products and categories.
- Suppliers.
- Supporting reusable forms and tables.
- Validation and error presentation.

### Dependencies

- Stable database migrations.
- Repository/service patterns established in Phase 2.
- Agreed product, SKU, category, and supplier fields.

### Completion criteria

- CRUD workflows pass unit, integration, and UI tests.
- Data validation is consistent.
- Deactivation and deletion behavior follows the documented policy.

## Phase 4: Inventory movements

### Work

- Stock balances.
- Movement history.
- Adjustments.
- Low-stock calculation.
- Location support only if approved.

### Dependencies

- Core master data.
- Approved inventory quantity and unit rules.
- Transaction and audit policies.

### Completion criteria

- Every stock change creates one traceable movement or is rejected.
- Stock calculations pass reproducible tests.
- Negative stock behavior follows approved rules.
- Adjustments include user-visible reasons and reference values.

## Phase 5: Purchasing

### Work

- Purchase drafts and lines.
- Receiving and partial receiving if required.
- Supplier purchase history.
- Purchase reversal/cancellation policy.

### Dependencies

- Supplier and product modules.
- Inventory transaction rules.
- Approved purchase status model.

### Completion criteria

- Atomic receiving updates stock and purchase state.
- Failure cases roll back fully.
- Purchase history and movement history reconcile.

## Phase 6: Sales

### Work

- Sales drafts and lines.
- Stock reservation or deduction.
- Totals and payment fields after requirements are confirmed.
- Sales reversal/cancellation policy.

### Dependencies

- Product and inventory modules.
- Approved tax, discount, and payment requirements.

### Completion criteria

- Stock and sales totals remain consistent.
- Reversals follow audit rules.
- Required sales validation is tested.

## Phase 7: Valuation and reporting

### Work

- Approved costing method.
- Inventory valuation.
- Operational dashboards.
- Low stock and movement reports.
- Print/export only after format approval.

### Dependencies

- Purchase and sales data.
- Reconciled movement history.
- Approved valuation and report requirements.

### Completion criteria

- Known fixtures reproduce exact valuation results.
- Reports reconcile with underlying stock data.
- Export or print behavior is tested on supported Windows versions.

## Phase 8: Stabilization and release

### Work

- Backup and restore.
- Packaging and installer.
- Upgrade and migration testing.
- Performance and UI testing.
- Release notes and support guidance.

### Completion criteria

- Upgrade from the previous database version succeeds in tests.
- Backup and restore are documented and verified.
- The installer starts the packaged application.
- Release smoke tests pass on the target Windows environment.
