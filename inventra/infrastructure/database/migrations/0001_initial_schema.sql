CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE
        CHECK (length(trim(name)) BETWEEN 1 AND 120),
    description TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL COLLATE NOCASE UNIQUE
        CHECK (length(trim(sku)) BETWEEN 1 AND 80),
    name TEXT NOT NULL CHECK (length(trim(name)) BETWEEN 1 AND 200),
    description TEXT NOT NULL DEFAULT '',
    category_id INTEGER NOT NULL
        REFERENCES categories (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    unit TEXT NOT NULL CHECK (length(trim(unit)) BETWEEN 1 AND 32),
    currency_code TEXT NOT NULL
        CHECK (currency_code GLOB '[A-Z][A-Z][A-Z]'),
    unit_cost_minor_units INTEGER NOT NULL DEFAULT 0
        CHECK (
            typeof(unit_cost_minor_units) = 'integer'
            AND unit_cost_minor_units >= 0
        ),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE suppliers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK (length(trim(name)) BETWEEN 1 AND 200),
    contact_name TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',
    address TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE purchase_orders (
    id INTEGER PRIMARY KEY,
    order_number TEXT NOT NULL UNIQUE
        CHECK (length(trim(order_number)) BETWEEN 1 AND 80),
    supplier_id INTEGER NOT NULL
        REFERENCES suppliers (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'placed', 'partially_received', 'received', 'cancelled')),
    currency_code TEXT NOT NULL
        CHECK (currency_code GLOB '[A-Z][A-Z][A-Z]'),
    ordered_at TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE purchase_order_items (
    id INTEGER PRIMARY KEY,
    purchase_order_id INTEGER NOT NULL
        REFERENCES purchase_orders (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    line_number INTEGER NOT NULL CHECK (line_number > 0),
    product_id INTEGER NOT NULL
        REFERENCES products (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    quantity_ordered_milliunits INTEGER NOT NULL
        CHECK (
            typeof(quantity_ordered_milliunits) = 'integer'
            AND quantity_ordered_milliunits > 0
        ),
    unit_cost_minor_units INTEGER NOT NULL
        CHECK (
            typeof(unit_cost_minor_units) = 'integer'
            AND unit_cost_minor_units >= 0
        ),
    UNIQUE (purchase_order_id, line_number)
);

CREATE TABLE inventory_movements (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL
        REFERENCES products (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    purchase_order_item_id INTEGER
        REFERENCES purchase_order_items (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    movement_type TEXT NOT NULL
        CHECK (movement_type IN ('receipt', 'issue', 'adjustment')),
    quantity_delta_milliunits INTEGER NOT NULL
        CHECK (
            typeof(quantity_delta_milliunits) = 'integer'
            AND quantity_delta_milliunits != 0
        ),
    reason TEXT NOT NULL DEFAULT '',
    reference TEXT NOT NULL DEFAULT '',
    occurred_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    CHECK (
        (movement_type = 'receipt' AND quantity_delta_milliunits > 0)
        OR (movement_type = 'issue' AND quantity_delta_milliunits < 0)
        OR movement_type = 'adjustment'
    )
);

CREATE TRIGGER validate_inventory_movement_purchase_item
BEFORE INSERT ON inventory_movements
WHEN NEW.purchase_order_item_id IS NOT NULL
    AND NOT EXISTS (
        SELECT 1
        FROM purchase_order_items
        WHERE id = NEW.purchase_order_item_id
          AND product_id = NEW.product_id
    )
BEGIN
    SELECT RAISE(ABORT, 'movement product must match purchase order item');
END;

CREATE INDEX idx_products_category_id ON products (category_id);
CREATE INDEX idx_products_name ON products (name COLLATE NOCASE);
CREATE INDEX idx_purchase_orders_supplier_id ON purchase_orders (supplier_id);
CREATE INDEX idx_purchase_orders_status ON purchase_orders (status);
CREATE INDEX idx_purchase_order_items_product_id ON purchase_order_items (product_id);
CREATE INDEX idx_inventory_movements_product_occurred
    ON inventory_movements (product_id, occurred_at);
CREATE INDEX idx_inventory_movements_purchase_item
    ON inventory_movements (purchase_order_item_id)
    WHERE purchase_order_item_id IS NOT NULL;

CREATE TRIGGER prevent_inventory_movement_update
BEFORE UPDATE ON inventory_movements
BEGIN
    SELECT RAISE(ABORT, 'inventory movements are immutable');
END;

CREATE TRIGGER prevent_inventory_movement_delete
BEFORE DELETE ON inventory_movements
BEGIN
    SELECT RAISE(ABORT, 'inventory movements cannot be deleted');
END;
