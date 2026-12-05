import sqlite3

import pytest

from inventra.domain.exceptions import DuplicateSkuError
from inventra.domain.entities.product import Product
from inventra.infrastructure.database.manager import DatabaseManager


EXPECTED_TABLES = {
    "categories",
    "products",
    "suppliers",
    "purchase_orders",
    "purchase_order_items",
    "inventory_movements",
}


def test_initialization_creates_schema_and_applies_migration(database):
    with database.connection() as connection:
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert EXPECTED_TABLES <= tables
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 1


def test_foreign_keys_are_enabled_on_each_connection(database):
    with database.connection() as connection:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1

    with pytest.raises(sqlite3.IntegrityError):
        with database.transaction() as connection:
            connection.execute(
                """
                INSERT INTO products (
                    sku, name, category_id, unit, currency_code
                ) VALUES ('NO-CATEGORY', 'Invalid', 999, 'each', 'USD')
                """
            )


def test_duplicate_sku_is_rejected_case_insensitively(repositories):
    categories, products = repositories
    category = categories.create("General")
    products.create(
        Product(None, "SKU-1", "First", category.id, "each", "USD", 125)
    )

    with pytest.raises(DuplicateSkuError):
        products.create(
            Product(None, "sku-1", "Duplicate", category.id, "each", "USD", 125)
        )


def test_repository_create_and_read(repositories):
    categories, products = repositories
    category = categories.create("Office")
    saved = products.create(
        Product(None, "PEN-01", "Pen", category.id, "each", "USD", 25)
    )

    loaded = products.get_by_sku("pen-01")
    assert loaded == saved


def test_transaction_commits(database):
    with database.transaction() as connection:
        connection.execute("INSERT INTO categories (name) VALUES ('Committed')")

    with database.connection() as connection:
        assert connection.execute(
            "SELECT name FROM categories WHERE name = 'Committed'"
        ).fetchone()["name"] == "Committed"


def test_transaction_rolls_back(database):
    with pytest.raises(RuntimeError, match="abort transaction"):
        with database.transaction() as connection:
            connection.execute("INSERT INTO categories (name) VALUES ('Rolled back')")
            raise RuntimeError("abort transaction")

    with database.connection() as connection:
        assert connection.execute(
            "SELECT 1 FROM categories WHERE name = 'Rolled back'"
        ).fetchone() is None


def test_data_persists_after_database_reopen(database, tmp_path):
    with database.transaction() as connection:
        connection.execute("INSERT INTO categories (name) VALUES ('Persistent')")

    reopened = DatabaseManager(tmp_path / "test.sqlite3")
    reopened.initialize()
    with reopened.connection() as connection:
        assert connection.execute(
            "SELECT name FROM categories WHERE name = 'Persistent'"
        ).fetchone()["name"] == "Persistent"


def test_initialization_is_idempotent(database):
    database.initialize()
    with database.connection() as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 1
        assert connection.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' "
            "AND name = 'products'"
        ).fetchone()[0] == 1


def test_currency_values_must_be_stored_as_integers(database):
    with database.transaction() as connection:
        category_id = connection.execute(
            "INSERT INTO categories (name) VALUES ('General')"
        ).lastrowid

    with pytest.raises(sqlite3.IntegrityError):
        with database.transaction() as connection:
            connection.execute(
                """
                INSERT INTO products (
                    sku, name, category_id, unit, currency_code,
                    unit_cost_minor_units
                ) VALUES ('FRACTION', 'Fractional cost', ?, 'each', 'USD', 1.5)
                """,
                (category_id,),
            )


def test_inventory_movement_history_is_immutable(database, repositories):
    categories, products = repositories
    category = categories.create("General")
    product = products.create(
        Product(None, "STOCK-1", "Item", category.id, "each", "USD", 100)
    )
    with database.transaction() as connection:
        movement_id = connection.execute(
            """
            INSERT INTO inventory_movements (
                product_id, movement_type, quantity_delta_milliunits
            ) VALUES (?, 'receipt', 1000)
            """,
            (product.id,),
        ).lastrowid

    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        with database.transaction() as connection:
            connection.execute(
                "UPDATE inventory_movements SET reason = 'edited' WHERE id = ?",
                (movement_id,),
            )

    with pytest.raises(sqlite3.IntegrityError, match="cannot be deleted"):
        with database.transaction() as connection:
            connection.execute(
                "DELETE FROM inventory_movements WHERE id = ?",
                (movement_id,),
            )


def test_movement_purchase_item_must_belong_to_same_product(database, repositories):
    categories, products = repositories
    category = categories.create("General")
    first = products.create(
        Product(None, "STOCK-1", "Item one", category.id, "each", "USD", 100)
    )
    second = products.create(
        Product(None, "STOCK-2", "Item two", category.id, "each", "USD", 100)
    )
    with database.transaction() as connection:
        supplier_id = connection.execute(
            "INSERT INTO suppliers (name) VALUES ('Supplier')"
        ).lastrowid
        order_id = connection.execute(
            """
            INSERT INTO purchase_orders (order_number, supplier_id, currency_code)
            VALUES ('PO-1', ?, 'USD')
            """,
            (supplier_id,),
        ).lastrowid
        item_id = connection.execute(
            """
            INSERT INTO purchase_order_items (
                purchase_order_id, line_number, product_id,
                quantity_ordered_milliunits, unit_cost_minor_units
            ) VALUES (?, 1, ?, 1000, 100)
            """,
            (order_id, first.id),
        ).lastrowid

    with pytest.raises(sqlite3.IntegrityError, match="must match"):
        with database.transaction() as connection:
            connection.execute(
                """
                INSERT INTO inventory_movements (
                    product_id, purchase_order_item_id, movement_type,
                    quantity_delta_milliunits
                ) VALUES (?, ?, 'receipt', 1000)
                """,
                (second.id, item_id),
            )


def test_failed_migration_rolls_back_schema_and_version(tmp_path):
    migrations = tmp_path / "migrations"
    migrations.mkdir()
    (migrations / "0001_broken.sql").write_text(
        "CREATE TABLE should_rollback (id INTEGER PRIMARY KEY); "
        "THIS IS NOT VALID SQL;",
        encoding="utf-8",
    )
    database = DatabaseManager(tmp_path / "broken.sqlite3", migrations)

    with pytest.raises(sqlite3.Error):
        database.initialize()

    with database.connection() as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 0
        assert connection.execute(
            "SELECT 1 FROM sqlite_master WHERE name = 'should_rollback'"
        ).fetchone() is None
