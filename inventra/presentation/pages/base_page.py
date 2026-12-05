from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from inventra.presentation.theme import ForestTheme


class PageFrame(QWidget):
    def __init__(
        self,
        title: str,
        subtitle: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("PageFrame")
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        title_block = QVBoxLayout()
        title_block.setSpacing(4)
        title_label = QLabel(title)
        title_label.setStyleSheet(
            f"font-size:20pt; font-weight:700; color:{ForestTheme.PRIMARY_TEXT};"
        )
        title_block.addWidget(title_label)
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setWordWrap(True)
            subtitle_label.setStyleSheet(
                f"color:{ForestTheme.SECONDARY_TEXT}; font-size:10pt;"
            )
            title_block.addWidget(subtitle_label)
        header.addLayout(title_block)
        header.addStretch()
        self.primary_action_area = QHBoxLayout()
        self.primary_action_area.setSpacing(8)
        header.addLayout(self.primary_action_area)
        root.addLayout(header)

        self.search_filter_area = QHBoxLayout()
        self.search_filter_area.setContentsMargins(0, 0, 0, 0)
        root.addLayout(self.search_filter_area)

        self.main_area = QVBoxLayout()
        self.main_area.setContentsMargins(0, 0, 0, 0)
        self.main_area.setSpacing(14)
        root.addLayout(self.main_area, 1)

        self.setStyleSheet(
            f"QWidget#PageFrame {{ background:{ForestTheme.WARM_BACKGROUND}; }}"
        )


class SectionCard(QFrame):
    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setStyleSheet(
            f"QFrame {{ background:{ForestTheme.SURFACE}; border:1px solid {ForestTheme.BORDER}; "
            f"border-radius:10px; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)
        heading = QLabel(title)
        heading.setStyleSheet(
            f"font-size:12pt; font-weight:700; color:{ForestTheme.PRIMARY_TEXT};"
        )
        layout.addWidget(heading)
        self.content_layout = layout
