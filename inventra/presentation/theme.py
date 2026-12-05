from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication


class ForestTheme:
    FOREST_900 = "#173B32"
    FOREST_800 = "#1F4A3D"
    FOREST_700 = "#28634F"
    FOREST_100 = "#E5F0E9"
    MINT_100 = "#DDF3E8"
    WARM_BACKGROUND = "#F7F8F5"
    SURFACE = "#FFFFFF"
    PRIMARY_TEXT = "#1D2924"
    SECONDARY_TEXT = "#66736C"
    BORDER = "#E1E7E2"
    SUCCESS = "#247A50"
    WARNING = "#A96B16"
    DANGER = "#B64242"
    INFORMATION = "#356B9A"


def application_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(QColor(ForestTheme.FOREST_900))
    painter = QPainter(pixmap)
    painter.setPen(QColor(ForestTheme.SURFACE))
    painter.setFont(QFont("Inter", 28, QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), 0x84, "I")
    painter.end()
    return QIcon(pixmap)


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    app.setWindowIcon(application_icon())
    app.setStyleSheet(
        f"""
        QWidget {{
            color: {ForestTheme.PRIMARY_TEXT};
            background: {ForestTheme.WARM_BACKGROUND};
            font-family: "Segoe UI", "Inter", sans-serif;
            font-size: 10pt;
        }}
        QLineEdit, QComboBox {{
            background: {ForestTheme.SURFACE};
            border: 1px solid {ForestTheme.BORDER};
            border-radius: 6px;
            padding: 8px 10px;
            selection-background-color: {ForestTheme.FOREST_700};
        }}
        QLineEdit:focus, QComboBox:focus {{
            border: 2px solid {ForestTheme.FOREST_700};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 24px;
        }}
        QTableWidget, QTableView {{
            background: {ForestTheme.SURFACE};
            alternate-background-color: {ForestTheme.WARM_BACKGROUND};
            gridline-color: {ForestTheme.BORDER};
            border: 1px solid {ForestTheme.BORDER};
            border-radius: 8px;
        }}
        QHeaderView::section {{
            background: {ForestTheme.WARM_BACKGROUND};
            color: {ForestTheme.SECONDARY_TEXT};
            border: none;
            border-bottom: 1px solid {ForestTheme.BORDER};
            padding: 10px 8px;
            font-weight: 600;
        }}
        QToolTip {{
            color: {ForestTheme.PRIMARY_TEXT};
            background: {ForestTheme.SURFACE};
            border: 1px solid {ForestTheme.BORDER};
        }}
        """
    )
