from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget

from inventra.application.services.dashboard_service import DashboardService
from inventra.presentation.pages.base_page import PageFrame, SectionCard
from inventra.presentation.theme import ForestTheme
from inventra.presentation.widgets.components import (
    DataTable,
    EmptyState,
    KPICard,
)


LOGGER = logging.getLogger(__name__)


class OverviewPage(PageFrame):
    def __init__(self, dashboard_service: DashboardService, parent: QWidget | None = None) -> None:
        super().__init__(
            "Dashboard",
            "Live inventory overview and recent activity",
            parent,
        )
        self._dashboard_service = dashboard_service
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        self.kpi_grid = QGridLayout()
        self.kpi_grid.setSpacing(12)
        layout.addLayout(self.kpi_grid)

        lower = QGridLayout()
        lower.setSpacing(12)
        self.recent_card = SectionCard("Recent stock movements")
        self.low_stock_card = SectionCard("Low-stock overview")
        self.summary_card = SectionCard("Inventory summary")
        lower.addWidget(self.recent_card, 0, 0, 1, 2)
        lower.addWidget(self.low_stock_card, 1, 0)
        lower.addWidget(self.summary_card, 1, 1)
        lower.setColumnStretch(0, 3)
        lower.setColumnStretch(1, 2)
        layout.addLayout(lower)
        layout.addStretch()
        scroll.setWidget(content)
        self.main_area.addWidget(scroll)
        self.refresh()

    def refresh(self) -> None:
        try:
            snapshot = self._dashboard_service.get_snapshot()
        except Exception:
            LOGGER.exception("Unable to load dashboard database data")
            self._show_database_error()
            return
        self._render(snapshot)

    def _clear_layout(self, layout: QGridLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _render(self, snapshot) -> None:
        self._clear_layout(self.kpi_grid)
        units = snapshot["units_in_stock_milliunits"] / 1000
        cards = (
            KPICard("Total products", f"{snapshot['total_products']:,}", "Active products"),
            KPICard("Units in stock", f"{units:,.3f}".rstrip("0").rstrip("."), "Sum of ledger movements"),
            KPICard("Low stock items", "Unavailable", "Reorder levels are not in the database"),
            KPICard("Inventory value", "Unavailable", "Valuation policy is not implemented"),
        )
        for index, card in enumerate(cards):
            self.kpi_grid.addWidget(card, 0, index)

        while self.recent_card.content_layout.count() > 1:
            item = self.recent_card.content_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()
        movements = snapshot["recent_movements"]
        if movements:
            rows = []
            for movement in movements:
                quantity = movement["quantity_delta_milliunits"] / 1000
                quantity_text = f"{quantity:+,.3f}".rstrip("0").rstrip(".")
                rows.append(
                    (
                        movement["occurred_at"],
                        movement["product_name"],
                        movement["sku"],
                        movement["movement_type"].title(),
                        quantity_text,
                        movement["reason"] or "—",
                    )
                )
            table = DataTable(
                ("Occurred", "Product", "SKU", "Movement", "Quantity", "Reason"),
                rows,
            )
            table.resizeRowsToContents()
            self.recent_card.content_layout.addWidget(table)
        else:
            self.recent_card.content_layout.addWidget(
                EmptyState(
                    "No stock movements",
                    "There are no inventory movements in the database.",
                )
            )

        while self.low_stock_card.content_layout.count() > 1:
            item = self.low_stock_card.content_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()
        self.low_stock_card.content_layout.addWidget(
            EmptyState(
                "Low-stock status unavailable",
                "No reorder-level or minimum-stock field is defined in the current database.",
            )
        )

        while self.summary_card.content_layout.count() > 1:
            item = self.summary_card.content_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()
        summary = QWidget()
        summary_layout = QVBoxLayout(summary)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(8)
        summary_layout.addWidget(
            self._summary_line("Active categories", f"{snapshot['active_category_count']:,}")
        )
        summary_layout.addWidget(
            self._summary_line(
                "Products with positive stock",
                f"{snapshot['products_with_stock_count']:,}",
            )
        )
        summary_layout.addWidget(
            self._summary_line(
                "Ledger records",
                f"{len(snapshot['recent_movements']):,} recent records shown",
            )
        )
        self.summary_card.content_layout.addWidget(summary)

    def _summary_line(self, label: str, value: str) -> QWidget:
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        name = QLabel(label)
        name.setStyleSheet(f"color:{ForestTheme.SECONDARY_TEXT};")
        number = QLabel(value)
        number.setStyleSheet(f"font-weight:700; color:{ForestTheme.PRIMARY_TEXT};")
        row_layout.addWidget(name)
        row_layout.addStretch()
        row_layout.addWidget(number)
        return row

    def _show_database_error(self) -> None:
        self._clear_layout(self.kpi_grid)
        self.kpi_grid.addWidget(
            KPICard("Dashboard", "Unavailable", "The database could not be read."),
            0,
            0,
        )
