from inventra.application.repositories import CategoryRepository, ProductRepository
from inventra.domain.entities.category import Category
from inventra.domain.entities.product import Product
from inventra.domain.exceptions import InvalidCategoryError, InvalidProductError


class CatalogService:
    """Coordinates catalog operations without depending on SQLite or Qt."""

    def __init__(
        self,
        categories: CategoryRepository,
        products: ProductRepository,
    ) -> None:
        self._categories = categories
        self._products = products

    def create_category(self, name: str) -> Category:
        normalized_name = name.strip()
        if not normalized_name:
            raise InvalidCategoryError("Category name cannot be empty.")
        return self._categories.create(normalized_name)

    def create_product(
        self,
        *,
        sku: str,
        name: str,
        category_id: int,
        unit: str,
        currency_code: str,
        unit_cost_minor_units: int,
    ) -> Product:
        normalized_sku = sku.strip()
        normalized_name = name.strip()
        normalized_unit = unit.strip()
        normalized_currency = currency_code.strip().upper()
        if not normalized_sku or not normalized_name or not normalized_unit:
            raise InvalidProductError("SKU, name, and unit are required.")
        if (
            len(normalized_currency) != 3
            or not normalized_currency.isascii()
            or not normalized_currency.isalpha()
        ):
            raise InvalidProductError(
                "Currency code must be three uppercase ASCII letters."
            )
        if type(unit_cost_minor_units) is not int:
            raise InvalidProductError(
                "Unit cost must be an integer number of minor units."
            )
        if unit_cost_minor_units < 0:
            raise InvalidProductError("Unit cost cannot be negative.")
        if not self._categories.exists(category_id):
            raise InvalidProductError(
                "The selected category does not exist or is inactive."
            )
        product = Product(
            id=None,
            sku=normalized_sku,
            name=normalized_name,
            category_id=category_id,
            unit=normalized_unit,
            currency_code=normalized_currency,
            unit_cost_minor_units=unit_cost_minor_units,
        )
        return self._products.create(product)
