# Inventra Functional Requirements

Status labels:

- **Implemented:** verified in source code.
- **Foundation:** partially established for the feature.
- **Planned:** required or proposed, but not implemented.
- **Unverified:** no evidence to determine status.

## Current status

| Module | Status | Verification |
|---|---|---|
| Project foundation | Implemented | Package, entry point, configuration, logging, pinned requirements |
| Application shell | Implemented | PySide6 window, Forest theme, sidebar, top bar, and stacked navigation |
| Mobile dashboard | Implemented foundation | Responsive read-only PWA over a token-protected local API |
| Desktop offline use | Implemented | Desktop continues using its local SQLite database |
| Mobile offline data | Not implemented | PWA shell may load offline; inventory data is never cached |
| Development hosting | Local only | API and PWA have documented local/same-network development setup; no production host |
| Products | Foundation | Schema, service boundary, repository create/read; no screens or full CRUD |
| Categories | Foundation | Schema and repository create; no screens or full CRUD |
| Suppliers | Foundation | Schema only; no repository or UI |
| Purchases | Foundation | Purchase-order schema only; no workflow |
| Sales | Planned | No approved schema or implementation |
| Stock movements | Foundation | Immutable ledger schema only; no posting/balance workflow |
| Inventory valuation | Planned | No implementation |
| Reports | Planned | No implementation |
| Authentication | Unverified | Not specified |

## Core modules

### 1. Products

- Create, update, deactivate, and search products.
- Assign categories and supplier information.
- Track SKU/barcode, unit, cost, and selling price.
- Define reorder and low-stock thresholds.
- Prevent duplicate identifiers where required.

### 2. Categories

- Maintain a manageable category hierarchy or flat category list.
- Search and filter products by category.

### 3. Suppliers

- Store supplier contact and business details.
- Search and view supplier products.
- Track purchase history.

### 4. Inventory

- View stock by product and location.
- Record quantities received and sold.
- Record adjustments with reason and audit history.
- Support stock movements from every inventory-changing operation.
- Prevent quantities from becoming negative if policy requires it.

### 5. Purchases

- Create purchase drafts.
- Add purchase lines.
- Record suppliers and costs.
- Receive purchases or partially receive them if approved.
- Apply received quantities and purchase cost consistently.
- Cancel or reverse purchases according to a defined audit policy.

### 6. Sales

- Create sales drafts.
- Add product lines.
- Record customer and sale date.
- Reserve or deduct stock on completion.
- Support cancellation or reversal according to an approved policy.
- Calculate totals, discounts, tax, and payment fields only after requirements are confirmed.

### 7. Stock movements

- Record movement type, product, quantity, source, reason, timestamp, and reference.
- Preserve movement history.
- Support audit and reconciliation reports.

### 8. Inventory valuation

- Calculate product value from the approved costing method.
- Preserve the method selected for the implementation.
- Compare valuation totals with stock movement and purchase records.
- Define FIFO, weighted average, or another method before implementation.

### 9. Reporting

- Dashboard for stock and operational alerts.
- Low-stock report.
- Stock movement report.
- Purchase and sales summaries.
- Inventory valuation report.
- Date, category, supplier, product, and location filters.
- On-screen export decisions should be made before implementation.

## Main workflows

1. Add a category and supplier.
2. Create a product.
3. Receive a purchase.
4. Review updated stock and movement history.
5. Record a sale.
6. Review stock, sales, and valuation.
7. Investigate discrepancies with an adjustment.
8. Export or print an approved operational report.

## Cross-cutting requirements

- Database transactions must be atomic.
- Destructive operations require confirmation.
- Validation errors must identify the affected field.
- Search and lists must remain responsive.
- Long-running operations should not freeze the UI.
- User-facing dates, currency, and units must be consistently formatted.
- A backup or restore policy is required before production use.

## Future capabilities

- Multiple warehouses or locations.
- Customer management.
- Barcode scanning.
- User accounts and role permissions.
- Import/export integrations.
- Multi-device synchronization.
- Cloud backup or cloud-hosted database.
- Purchase approvals.
- Batch and serial tracking.
- Automated reorder points.

Each future capability requires a separate design decision and is not implied by the current repository.
