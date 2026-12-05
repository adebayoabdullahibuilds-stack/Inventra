from fastapi.testclient import TestClient

from inventra.api.app import create_app
from inventra.application.services.dashboard_service import DashboardService


API_TOKEN = "test-token-that-is-at-least-thirty-two-characters"


class ExampleDashboardRepository:
    def snapshot(self):
        return {
            "total_products": 2,
            "units_in_stock_milliunits": 1500,
            "low_stock_items": None,
            "inventory_value_minor_units": None,
            "inventory_currency_code": None,
            "recent_movements": [
                {
                    "product_name": "Widget",
                    "sku": "W-1",
                    "movement_type": "receipt",
                    "quantity_delta_milliunits": 1500,
                    "occurred_at": "2026-12-05T00:00:00Z",
                    "reason": "Initial delivery",
                }
            ],
            "active_category_count": 1,
            "products_with_stock_count": 1,
        }


def test_dashboard_api_requires_a_valid_bearer_token():
    client = TestClient(
        create_app(
            DashboardService(ExampleDashboardRepository()),
            api_token=API_TOKEN,
        )
    )

    assert client.get("/api/v1/dashboard").status_code == 401
    assert client.get(
        "/api/v1/dashboard",
        headers={"Authorization": "Bearer wrong-token"},
    ).status_code == 401


def test_dashboard_api_returns_real_service_shape_for_authorized_client():
    client = TestClient(
        create_app(
            DashboardService(ExampleDashboardRepository()),
            api_token=API_TOKEN,
            cors_origins=("https://inventra.example.test",),
        )
    )

    response = client.get(
        "/api/v1/dashboard",
        headers={
            "Authorization": f"Bearer {API_TOKEN}",
            "Origin": "https://inventra.example.test",
        },
    )

    assert response.status_code == 200
    assert response.json()["total_products"] == 2
    assert response.json()["recent_movements"][0]["sku"] == "W-1"
    assert response.json()["inventory_value_minor_units"] is None
    assert response.headers["access-control-allow-origin"] == "https://inventra.example.test"


def test_dashboard_api_rejects_weak_tokens_and_wildcard_cors():
    service = DashboardService(ExampleDashboardRepository())

    try:
        create_app(service, api_token="short")
    except ValueError as error:
        assert "32 characters" in str(error)
    else:
        raise AssertionError("A weak API token must be rejected.")

    try:
        create_app(service, api_token=API_TOKEN, cors_origins=("*",))
    except ValueError as error:
        assert "Wildcard CORS" in str(error)
    else:
        raise AssertionError("Wildcard CORS must be rejected.")
