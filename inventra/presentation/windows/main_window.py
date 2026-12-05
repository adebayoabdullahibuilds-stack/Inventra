from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from inventra.application.services.dashboard_service import DashboardService
from inventra.presentation.pages.overview_page import OverviewPage
from inventra.presentation.pages.placeholder_page import PlaceholderPage
from inventra.presentation.theme import ForestTheme, application_icon
from inventra.presentation.widgets.toast import Toast
from inventra.presentation.windows.sidebar import Sidebar
from inventra.presentation.windows.top_bar import TopBar


PAGE_TITLES = {
    "overview": "Dashboard",
    "products": "Products",
    "categories": "Categories",
    "inventory": "Inventory",
    "suppliers": "Suppliers",
    "purchases": "Purchases",
    "sales": "Sales / Dispatch",
    "reports": "Reports",
    "settings": "Settings",
}


class MainWindow(QMainWindow):
    def __init__(self, dashboard_service: DashboardService, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Inventra - Smarter Inventory. Better Business.")
        self.setWindowIcon(application_icon())
        self.setMinimumSize(1024, 680)
        self.resize(1280, 800)

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.sidebar = Sidebar()
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        self.top_bar = TopBar()
        self.stack = QStackedWidget()
        content_layout.addWidget(self.top_bar)
        content_layout.addWidget(self.stack, 1)
        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(content, 1)
        self.setCentralWidget(root)

        self._pages: dict[str, QWidget] = {}
        self._create_pages(dashboard_service)
        self.sidebar.navigate.connect(self.navigate)
        self.top_bar.navigate_settings.connect(lambda: self.navigate("settings"))
        self.top_bar.search.textChanged.connect(self._global_search_changed)
        self.top_bar.search.returnPressed.connect(
            lambda: self._show_search_unavailable()
        )
        self.top_bar.findChild(QWidget, "Notifications")
        notification_button = next(
            (widget for widget in self.top_bar.findChildren(QPushButton) if widget.text() == "Notifications"),
            None,
        )
        if notification_button is not None:
            notification_button.clicked.connect(self._show_notifications)

        self.navigate("overview")

    def _create_pages(self, dashboard_service: DashboardService) -> None:
        overview = OverviewPage(dashboard_service)
        self._pages["overview"] = overview
        self.stack.addWidget(overview)

        descriptions = {
            "products": "Manage the product catalog and catalog data.",
            "categories": "Organize products by category.",
            "inventory": "Review on-hand inventory and movement history.",
            "suppliers": "Maintain supplier master data.",
            "purchases": "Manage purchase orders and receiving.",
            "sales": "Manage sales and dispatch workflows.",
            "reports": "Generate inventory and operations reports.",
            "settings": "Configure application preferences.",
        }
        for page_id, title in PAGE_TITLES.items():
            if page_id == "overview":
                continue
            page = PlaceholderPage(title, descriptions[page_id])
            self._pages[page_id] = page
            self.stack.addWidget(page)

    def navigate(self, page_id: str) -> None:
        page = self._pages.get(page_id)
        if page is None:
            return
        self.sidebar.set_active(page_id)
        self.top_bar.set_title(PAGE_TITLES[page_id])
        self.stack.setCurrentWidget(page)

    def _global_search_changed(self, text: str) -> None:
        # Global search is intentionally non-filtering until a search scope is approved.
        return

    def _show_search_unavailable(self) -> None:
        toast = Toast("Global search is not available in this phase", "information", self)
        toast.resize(320, 58)
        toast.move(self.width() - toast.width() - 24, 82)
        toast.show()

    def _show_notifications(self) -> None:
        toast = Toast("No new notifications", "information", self)
        toast.resize(280, 58)
        toast.move(self.width() - toast.width() - 24, 82)
        toast.show()
