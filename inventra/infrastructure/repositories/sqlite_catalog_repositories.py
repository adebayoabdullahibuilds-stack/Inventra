import sqlite3

from inventra.domain.entities.category import Category
from inventra.domain.entities.product import Product
from inventra.domain.exceptions import DuplicateSkuError, PersistenceError
from inventra.infrastructure.database.manager import DatabaseManager


class SqliteCategoryRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def create(self, name: str) -> Category:
        try:
            with self._database.transaction() as connection:
                cursor = connection.execute(
                    "INSERT INTO categories (name) VALUES (?)",
                    (name,),
                )
                category_id = cursor.lastrowid
        except sqlite3.IntegrityError as error:
            raise PersistenceError(f"Could not create category: {error}") from error
        return Category(id=category_id, name=name)

    def exists(self, category_id: int) -> bool:
        with self._database.connection() as connection:
            row = connection.execute(
                "SELECT 1 FROM categories WHERE id = ? AND is_active = 1",
                (category_id,),
            ).fetchone()
        return row is not None


class SqliteProductRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def create(self, product: Product) -> Product:
        try:
            with self._database.transaction() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO products (
                        sku, name, category_id, unit, currency_code,
                        unit_cost_minor_units
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        product.sku,
                        product.name,
                        product.category_id,
                        product.unit,
                        product.currency_code,
                        product.unit_cost_minor_units,
                    ),
                )
                product_id = cursor.lastrowid
        except sqlite3.IntegrityError as error:
            if "UNIQUE constraint failed: products.sku" in str(error):
                raise DuplicateSkuError(
                    f"SKU is already in use: {product.sku}"
                ) from error
            raise PersistenceError(f"Could not create product: {error}") from error
        return Product(
            id=product_id,
            sku=product.sku,
            name=product.name,
            category_id=product.category_id,
            unit=product.unit,
            currency_code=product.currency_code,
            unit_cost_minor_units=product.unit_cost_minor_units,
        )

    def get_by_sku(self, sku: str) -> Product | None:
        with self._database.connection() as connection:
            row = connection.execute(
                """
                SELECT id, sku, name, category_id, unit, currency_code,
                       unit_cost_minor_units
                FROM products
                WHERE sku = ? COLLATE NOCASE
                """,
                (sku,),
            ).fetchone()
        if row is None:
            return None
        return Product(
            id=row["id"],
            sku=row["sku"],
            name=row["name"],
            category_id=row["category_id"],
            unit=row["unit"],
            currency_code=row["currency_code"],
            unit_cost_minor_units=row["unit_cost_minor_units"],
        )
