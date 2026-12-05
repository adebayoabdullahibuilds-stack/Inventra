from inventra.application.services.dashboard_service import DashboardService


class EmptyDashboardRepository:
    def snapshot(self):
        return {
            "total_products": 0,
            "units_in_stock_milliunits": 0,
            "low_stock_items": None,
            "inventory_value_minor_units": None,
            "inventory_currency_code": None,
            "recent_movements": [],
            "active_category_count": 0,
            "products_with_stock_count": 0,
        }


def test_dashboard_service_returns_repository_snapshot():
    service = DashboardService(EmptyDashboardRepository())

    snapshot = service.get_snapshot()

    assert snapshot["total_products"] == 0
    assert snapshot["low_stock_items"] is None
    assert snapshot["recent_movements"] == []
