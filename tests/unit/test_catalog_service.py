import pytest

from inventra.application.services.catalog_service import CatalogService
from inventra.domain.exceptions import InvalidProductError


def test_catalog_service_normalizes_product_input(repositories):
    categories, products = repositories
    category = categories.create("General")
    service = CatalogService(categories, products)

    product = service.create_product(
        sku="  sku-1 ",
        name=" Item ",
        category_id=category.id,
        unit=" each ",
        currency_code="usd",
        unit_cost_minor_units=125,
    )

    assert product.sku == "sku-1"
    assert product.name == "Item"
    assert product.unit == "each"
    assert product.currency_code == "USD"


def test_catalog_service_rejects_non_integer_money(repositories):
    categories, products = repositories
    category = categories.create("General")
    service = CatalogService(categories, products)

    with pytest.raises(InvalidProductError, match="integer"):
        service.create_product(
            sku="SKU-1",
            name="Item",
            category_id=category.id,
            unit="each",
            currency_code="USD",
            unit_cost_minor_units=1.5,
        )


def test_catalog_service_rejects_missing_category(repositories):
    categories, products = repositories
    service = CatalogService(categories, products)

    with pytest.raises(InvalidProductError, match="category"):
        service.create_product(
            sku="SKU-1",
            name="Item",
            category_id=999,
            unit="each",
            currency_code="USD",
            unit_cost_minor_units=10,
        )
