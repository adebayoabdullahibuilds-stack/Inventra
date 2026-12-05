# Inventra Database Design

**Status:** Phase 2 implemented baseline; currency and inventory policy decisions remain subject to product approval.

## Database and migration strategy

- SQLite is the local persistence engine; access uses Python's standard-library `sqlite3`.
- The default Windows database path is `%LOCALAPPDATA%\Inventra\inventra.sqlite3`.
- `INVENTRA_DATA_DIR` can override the data directory for development and controlled deployments.
- Migrations are ordered SQL files named `NNNN_description.sql` under `inventra/infrastructure/database/migrations/`.
- `PRAGMA user_version` stores the schema version. Migrations execute in individual `BEGIN IMMEDIATE` transactions and update the version only after their SQL succeeds.
- Startup applies unapplied migrations, rejects gaps and unsupported newer schema versions, and does not create sample records.
- Every opened connection enables and verifies foreign keys, sets a bounded busy timeout, and is closed by a context manager.
- Application writes use the database manager's transaction context, which commits on success and rolls back on exceptions.

## Implemented tables

The initial migration creates these columns and constraints:

| Table | Columns |
|---|---|
| `categories` | `id`, `name`, `description`, `is_active`, `created_at`, `updated_at` |
| `products` | `id`, `sku`, `name`, `description`, `category_id`, `unit`, `currency_code`, `unit_cost_minor_units`, `is_active`, `created_at`, `updated_at` |
| `suppliers` | `id`, `name`, `contact_name`, `email`, `phone`, `address`, `is_active`, `created_at`, `updated_at` |
| `purchase_orders` | `id`, `order_number`, `supplier_id`, `status`, `currency_code`, `ordered_at`, `notes`, `created_at`, `updated_at` |
| `purchase_order_items` | `id`, `purchase_order_id`, `line_number`, `product_id`, `quantity_ordered_milliunits`, `unit_cost_minor_units` |
| `inventory_movements` | `id`, `product_id`, `purchase_order_item_id`, `movement_type`, `quantity_delta_milliunits`, `reason`, `reference`, `occurred_at` |

Identifiers are SQLite `INTEGER PRIMARY KEY`; flags and quantities are integers; descriptive values and timestamps are `TEXT`. The column details below describe rules enforced by migration 0001.

### `categories`

Category name is required and unique without case sensitivity. `is_active` supports deactivation while retaining references. Created/updated UTC timestamps are stored as ISO-like text.

### `products`

SKU is required and unique without case sensitivity. Products reference a category using `ON DELETE RESTRICT`. Product cost is a non-negative integer number of currency minor units, accompanied by a three-letter uppercase currency code. Products can be deactivated rather than deleted.

### `suppliers`

Stores supplier name, contact, email, phone, address, active state, and timestamps. Referenced supplier records cannot be deleted while retained by a purchase order.

### `purchase_orders`

Stores a unique order number, supplier reference, currency code, optional ordered timestamp, notes, and timestamps. The provisional status constraint allows `draft`, `placed`, `partially_received`, `received`, and `cancelled`; no workflow or transition service is implemented.

### `purchase_order_items`

References an order and product, stores a positive line number, requested quantity as integer milliunits, and unit cost as integer currency minor units in the purchase order's currency. A line number is unique within an order.

### `inventory_movements`

Stores product, optional purchase-order-item reference, movement kind, signed quantity delta in integer milliunits, reason/reference, and UTC timestamp. Receipts require positive deltas; issues require negative deltas; adjustments may be either sign but cannot be zero. A linked purchase-order item must belong to the same product. Database triggers reject update and delete to preserve ledger history.

Movement records are not yet produced by a receiving, sale, or adjustment workflow. When such a workflow is implemented, changing stock and inserting its corresponding movement must occur in the same transaction. No on-hand balance or sample stock is created by Phase 2.

## Numeric representation

- **Money:** integer minor units with an explicit three-letter uppercase currency code. The schema checks the code's format, not membership in an ISO currency registry. SQLite `typeof()` checks reject non-integer amounts. The code does not perform currency conversion or define decimal formatting.
- **Quantity:** integer milliunits (`1,000` milliunits = `1` product unit). SQLite `typeof()` checks reject non-integer values. The product unit is a label, not a unit-conversion system.

These are safe storage conventions for the current schema, but currency exponent, rounding, quantity precision, and unit conversion are product decisions to confirm before purchase/valuation workflows.

## Constraints and indexes

- Primary keys are SQLite integer primary keys.
- Product SKU, category name, order number, and order line number constraints prevent duplicates.
- Foreign keys use `ON UPDATE RESTRICT` and `ON DELETE RESTRICT`.
- Indexes: `idx_products_category_id`, `idx_products_name`, `idx_purchase_orders_supplier_id`, `idx_purchase_orders_status`, `idx_purchase_order_items_product_id`, `idx_inventory_movements_product_occurred`, and partial index `idx_inventory_movements_purchase_item`.
- Transaction-referenced records are retained and can be deactivated rather than hard-deleted.

## Deliberately absent

- Sales/dispatch tables: no approved sales requirements are documented.
- Stored stock balances: no stock operation service is implemented, so there is no cached balance to keep synchronized.
- Warehouses, customers, taxes, payment records, valuation layers, and user accounts: requirements remain unapproved.

## Outstanding decisions before production workflows

1. Confirm supported currencies and their minor-unit exponents/rounding.
2. Confirm quantity precision, units, and any conversions needed.
3. Decide whether purchase order items need received quantity/status snapshots and partial receiving records.
4. Define rules for supplier/product edits after transactions exist.
5. Define reporting periods, time-zone display, and audit actor fields.
6. Define backup, restore, and migration recovery policy.
7. Approve sales/dispatch requirements before designing their schema.
