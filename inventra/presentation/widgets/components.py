from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QPushButton,
)

from inventra.presentation.theme import ForestTheme


class PrimaryButton(QPushButton):
    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(38)
        self.setStyleSheet(
            f"QPushButton {{ background:{ForestTheme.FOREST_800}; color:white; "
            f"border:none; border-radius:6px; padding:8px 16px; font-weight:600; }}"
            f"QPushButton:hover {{ background:{ForestTheme.FOREST_700}; }}"
            f"QPushButton:pressed {{ background:{ForestTheme.FOREST_900}; }}"
            f"QPushButton:disabled {{ background:{ForestTheme.BORDER}; color:{ForestTheme.SECONDARY_TEXT}; }}"
        )


class SecondaryButton(QPushButton):
    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(38)
        self.setStyleSheet(
            f"QPushButton {{ background:{ForestTheme.SURFACE}; color:{ForestTheme.PRIMARY_TEXT}; "
            f"border:1px solid {ForestTheme.BORDER}; border-radius:6px; padding:8px 16px; font-weight:600; }}"
            f"QPushButton:hover {{ background:{ForestTheme.FOREST_100}; border-color:{ForestTheme.FOREST_700}; }}"
        )


class DestructiveButton(QPushButton):
    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(38)
        self.setStyleSheet(
            f"QPushButton {{ background:{ForestTheme.SURFACE}; color:{ForestTheme.DANGER}; "
            f"border:1px solid {ForestTheme.DANGER}; border-radius:6px; padding:8px 16px; font-weight:600; }}"
            f"QPushButton:hover {{ background:{ForestTheme.DANGER}; color:white; }}"
        )


class SearchInput(QLineEdit):
    def __init__(self, placeholder: str = "Search...", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setClearButtonEnabled(True)
        self.setMinimumHeight(38)
        self.setMinimumWidth(220)


class FormField(QWidget):
    def __init__(self, label: str, placeholder: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        title = QLabel(label)
        title.setStyleSheet(f"font-weight:600; color:{ForestTheme.PRIMARY_TEXT};")
        self.input = QLineEdit()
        self.input.setPlaceholderText(placeholder)
        layout.addWidget(title)
        layout.addWidget(self.input)


class Dropdown(QComboBox):
    def __init__(self, items: Sequence[str] = (), parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(38)
        self.addItems(list(items))


class KPICard(QFrame):
    def __init__(self, label: str, value: str, detail: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(
            f"QFrame {{ background:{ForestTheme.SURFACE}; border:1px solid {ForestTheme.BORDER}; "
            f"border-radius:10px; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(7)
        title = QLabel(label.upper())
        title.setStyleSheet(f"color:{ForestTheme.SECONDARY_TEXT}; font-size:9pt; font-weight:700;")
        self.value_label = QLabel(value)
        value_font = QFont("Segoe UI", 22)
        value_font.setBold(True)
        self.value_label.setFont(value_font)
        self.value_label.setStyleSheet(f"color:{ForestTheme.FOREST_900};")
        detail_label = QLabel(detail)
        detail_label.setWordWrap(True)
        detail_label.setStyleSheet(f"color:{ForestTheme.SECONDARY_TEXT};")
        layout.addWidget(title)
        layout.addWidget(self.value_label)
        layout.addWidget(detail_label)


class DataTable(QTableWidget):
    def __init__(
        self,
        columns: Sequence[str],
        rows: Sequence[Sequence[str]] = (),
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setColumnCount(len(columns))
        self.setHorizontalHeaderLabels(list(columns))
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setAlternatingRowColors(True)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setMinimumHeight(180)
        self.horizontalHeader().setStretchLastSection(True)
        self.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column_index, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    if column_index >= 2
                    else Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                )
                self.setItem(row_index, column_index, item)
        self.resizeColumnsToContents()


class StatusBadge(QLabel):
    def __init__(self, text: str, tone: str = "information", parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        colors = {
            "success": (ForestTheme.SUCCESS, "#EAF4EE"),
            "warning": (ForestTheme.WARNING, "#F7EEDB"),
            "danger": (ForestTheme.DANGER, "#F8EAEA"),
            "information": (ForestTheme.INFORMATION, "#EAF1F7"),
            "neutral": (ForestTheme.SECONDARY_TEXT, ForestTheme.FOREST_100),
        }
        foreground, background = colors.get(tone, colors["information"])
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(
            f"color:{foreground}; background:{background}; border-radius:10px; "
            f"padding:4px 9px; font-weight:600;"
        )


class EmptyState(QWidget):
    def __init__(self, title: str, message: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 32, 24, 32)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading = QLabel(title)
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet(f"font-size:13pt; font-weight:700; color:{ForestTheme.PRIMARY_TEXT};")
        body = QLabel(message)
        body.setAlignment(Qt.AlignmentFlag.AlignCenter)
        body.setWordWrap(True)
        body.setStyleSheet(f"color:{ForestTheme.SECONDARY_TEXT};")
        layout.addWidget(heading)
        layout.addWidget(body)


class ConfirmationDialog(QDialog):
    confirmed = Signal()

    def __init__(self, title: str, message: str, confirm_text: str = "Confirm", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        heading = QLabel(title)
        heading.setStyleSheet(f"font-size:14pt; font-weight:700;")
        body = QLabel(message)
        body.setWordWrap(True)
        body.setStyleSheet(f"color:{ForestTheme.SECONDARY_TEXT};")
        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = SecondaryButton("Cancel")
        confirm = DestructiveButton(confirm_text)
        cancel.clicked.connect(self.reject)
        confirm.clicked.connect(self._confirm)
        buttons.addWidget(cancel)
        buttons.addWidget(confirm)
        layout.addWidget(heading)
        layout.addWidget(body)
        layout.addSpacing(12)
        layout.addLayout(buttons)

    def _confirm(self) -> None:
        self.confirmed.emit()
        self.accept()
