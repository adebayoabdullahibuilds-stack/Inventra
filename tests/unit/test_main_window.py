import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from inventra.application.services.dashboard_service import DashboardService
from inventra.presentation.windows.main_window import MainWindow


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


@pytest.fixture(scope="module")
def app():
    application = QApplication.instance() or QApplication([])
    yield application


def test_main_window_navigation_switches_pages(app):
    window = MainWindow(DashboardService(EmptyDashboardRepository()))

    for page_id in (
        "overview",
        "products",
        "categories",
        "inventory",
        "suppliers",
        "purchases",
        "sales",
        "reports",
        "settings",
    ):
        window.navigate(page_id)
        assert window.sidebar._buttons[page_id].isChecked()
        assert window.stack.currentWidget() is window._pages[page_id]
        assert window.top_bar.title.text()

    window.close()


def test_main_window_has_supported_minimum_size(app):
    window = MainWindow(DashboardService(EmptyDashboardRepository()))

    assert window.minimumWidth() >= 1024
    assert window.minimumHeight() >= 680

    window.close()


def test_sidebar_can_collapse_and_expand(app):
    window = MainWindow(DashboardService(EmptyDashboardRepository()))

    assert not window.sidebar.is_collapsed()
    window.sidebar.toggle()
    assert window.sidebar.is_collapsed()
    assert window.sidebar.width() == 72
    window.sidebar.toggle()
    assert not window.sidebar.is_collapsed()
    assert window.sidebar.width() == 236

    window.close()
