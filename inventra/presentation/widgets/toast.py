from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QFrame, QLabel, QHBoxLayout, QWidget

from inventra.presentation.theme import ForestTheme


class Toast(QFrame):
    def __init__(self, message: str, tone: str = "information", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        colors = {
            "success": ForestTheme.SUCCESS,
            "warning": ForestTheme.WARNING,
            "danger": ForestTheme.DANGER,
            "information": ForestTheme.INFORMATION,
        }
        color = colors.get(tone, ForestTheme.INFORMATION)
        self.setStyleSheet(
            f"QFrame {{ background:{ForestTheme.SURFACE}; border:1px solid {color}; "
            f"border-left:5px solid {color}; border-radius:8px; }}"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        label = QLabel(message)
        label.setWordWrap(True)
        layout.addWidget(label)
        self.adjustSize()
        QTimer.singleShot(4500, self.close)
