from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)

from inventra.presentation.theme import ForestTheme
from inventra.presentation.widgets.components import SearchInput


class TopBar(QWidget):
    navigate_settings = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(68)
        self.setStyleSheet(
            f"background:{ForestTheme.SURFACE}; border-bottom:1px solid {ForestTheme.BORDER};"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 10, 20, 10)
        layout.setSpacing(12)
        self.title = QLabel("Dashboard")
        self.title.setStyleSheet(f"font-size:13pt; font-weight:700;")
        layout.addWidget(self.title)
        self.breadcrumb = QLabel("Workspace / Dashboard")
        self.breadcrumb.setStyleSheet(
            f"color:{ForestTheme.SECONDARY_TEXT}; font-size:9pt;"
        )
        layout.addWidget(self.breadcrumb)
        layout.addStretch()
        self.search = SearchInput("Search Inventra")
        self.search.setMaximumWidth(280)
        self.search.setToolTip("Global search is not implemented in this phase")
        self.search.setPlaceholderText("Search (not available)")
        layout.addWidget(self.search)
        notification = QPushButton("Notifications")
        notification.setCursor(self.cursor())
        notification.setToolTip("Notifications")
        notification.setFixedHeight(38)
        notification.setStyleSheet(
            f"QPushButton {{ background:{ForestTheme.SURFACE}; border:1px solid {ForestTheme.BORDER}; "
            f"border-radius:6px; padding:8px 12px; }} "
            f"QPushButton:hover {{ background:{ForestTheme.FOREST_100}; }}"
        )
        layout.addWidget(notification)
        profile = QPushButton("App")
        profile.setFixedSize(38, 38)
        profile.setToolTip("Application settings")
        profile.setCursor(self.cursor())
        profile.setStyleSheet(
            f"QPushButton {{ background:{ForestTheme.FOREST_100}; color:{ForestTheme.FOREST_900}; "
            f"border:none; border-radius:19px; font-weight:700; }}"
            f"QPushButton:hover {{ background:{ForestTheme.MINT_100}; }}"
        )
        profile.clicked.connect(self.navigate_settings.emit)
        layout.addWidget(profile)

    def set_title(self, title: str) -> None:
        self.title.setText(title)
        self.breadcrumb.setText(f"Workspace / {title}")
