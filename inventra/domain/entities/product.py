from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: int | None
    sku: str
    name: str
    category_id: int
    unit: str
    currency_code: str
    unit_cost_minor_units: int
