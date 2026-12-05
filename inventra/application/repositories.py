from typing import Protocol, TypedDict

from inventra.domain.entities.category import Category
from inventra.domain.entities.product import Product


class CategoryRepository(Protocol):
    def create(self, name: str) -> Category: ...

    def exists(self, category_id: int) -> bool: ...


class ProductRepository(Protocol):
    def create(self, product: Product) -> Product: ...

    def get_by_sku(self, sku: str) -> Product | None: ...


class MovementRow(TypedDict):
    product_name: str
    sku: str
    movement_type: str
    quantity_delta_milliunits: int
    occurred_at: str
    reason: str


class DashboardSnapshot(TypedDict):
    total_products: int
    units_in_stock_milliunits: int
    low_stock_items: int | None
    inventory_value_minor_units: int | None
    inventory_currency_code: str | None
    recent_movements: list[MovementRow]
    active_category_count: int
    products_with_stock_count: int
