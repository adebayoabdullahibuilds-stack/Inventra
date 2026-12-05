from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from inventra.presentation.theme import ForestTheme


class LoadingState(QWidget):
    def __init__(self, message: str = "Loading...", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label = QLabel(message)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet(
            f"color:{ForestTheme.SECONDARY_TEXT}; font-size:12pt; "
            f"background:{ForestTheme.SURFACE}; border:1px solid {ForestTheme.BORDER}; "
            f"border-radius:8px; padding:16px 24px;"
        )
        layout.addWidget(label)
