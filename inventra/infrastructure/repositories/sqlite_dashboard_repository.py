from __future__ import annotations

from inventra.application.repositories import DashboardSnapshot, MovementRow
from inventra.infrastructure.database.manager import DatabaseManager


class SqliteDashboardRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def snapshot(self) -> DashboardSnapshot:
        with self._database.connection() as connection:
            total_products = int(
                connection.execute(
                    "SELECT COUNT(*) FROM products WHERE is_active = 1"
                ).fetchone()[0]
            )
            movement_row = connection.execute(
                "SELECT COALESCE(SUM(quantity_delta_milliunits), 0) "
                "FROM inventory_movements"
            ).fetchone()
            units_in_stock = int(movement_row[0])
            active_category_count = int(
                connection.execute(
                    "SELECT COUNT(*) FROM categories WHERE is_active = 1"
                ).fetchone()[0]
            )
            products_with_stock_count = int(
                connection.execute(
                    """
                    SELECT COUNT(*)
                    FROM (
                        SELECT product_id
                        FROM inventory_movements
                        GROUP BY product_id
                        HAVING SUM(quantity_delta_milliunits) > 0
                    )
                    """
                ).fetchone()[0]
            )
            movement_rows = connection.execute(
                """
                SELECT p.name AS product_name, p.sku, m.movement_type,
                       m.quantity_delta_milliunits, m.occurred_at, m.reason
                FROM inventory_movements AS m
                JOIN products AS p ON p.id = m.product_id
                ORDER BY m.occurred_at DESC, m.id DESC
                LIMIT 8
                """
            ).fetchall()

        recent: list[MovementRow] = [
            {
                "product_name": row["product_name"],
                "sku": row["sku"],
                "movement_type": row["movement_type"],
                "quantity_delta_milliunits": int(row["quantity_delta_milliunits"]),
                "occurred_at": row["occurred_at"],
                "reason": row["reason"],
            }
            for row in movement_rows
        ]
        return {
            "total_products": total_products,
            "units_in_stock_milliunits": units_in_stock,
            "low_stock_items": None,
            "inventory_value_minor_units": None,
            "inventory_currency_code": None,
            "recent_movements": recent,
            "active_category_count": active_category_count,
            "products_with_stock_count": products_with_stock_count,
        }
