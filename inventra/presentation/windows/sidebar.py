from __future__ import annotations

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QLabel,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from inventra.presentation.theme import ForestTheme


NAVIGATION = (
    ("WORKSPACE", (
        ("overview", "Dashboard", "DB"),
        ("products", "Products", "PR"),
        ("categories", "Categories", "CA"),
        ("inventory", "Inventory", "IN"),
        ("suppliers", "Suppliers", "SU"),
        ("purchases", "Purchases", "PO"),
        ("sales", "Sales / Dispatch", "SD"),
    )),
    ("INSIGHTS", (
        ("reports", "Reports", "RP"),
    )),
    ("PREFERENCES", (
        ("settings", "Settings", "ST"),
    )),
)


class Sidebar(QWidget):
    navigate = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(236)
        self.setStyleSheet(
            f"""
            QWidget#Sidebar {{
                background:{ForestTheme.FOREST_900};
                border:none;
            }}
            """
        )
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 18, 14, 16)
        root.setSpacing(8)

        brand = QLabel("INVENTRA")
        brand.setObjectName("Brand")
        brand.setStyleSheet(
            f"color:white; font-size:15pt; font-weight:800; letter-spacing:1px; padding:4px 8px 18px 8px;"
        )
        root.addWidget(brand)

        self.toggle_button = QToolButton()
        self.toggle_button.setObjectName("SidebarToggle")
        self.toggle_button.setText("‹")
        self.toggle_button.setToolTip("Collapse sidebar")
        self.toggle_button.setAutoRaise(True)
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.toggle_button.setFixedSize(32, 32)
        self.toggle_button.setStyleSheet(
            f"""
            QToolButton {{
                color:{ForestTheme.MINT_100};
                background:{ForestTheme.FOREST_800};
                border:none;
                border-radius:6px;
                font-size:14pt;
                font-weight:700;
            }}
            QToolButton:hover {{ background:{ForestTheme.FOREST_700}; color:white; }}
            QToolButton:focus {{ border:1px solid {ForestTheme.MINT_100}; }}
            """
        )
        self.toggle_button.clicked.connect(self.toggle)
        root.addWidget(self.toggle_button, 0, Qt.AlignmentFlag.AlignRight)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"background:{ForestTheme.FOREST_900};")
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(5)

        self._buttons: dict[str, QToolButton] = {}
        self._navigation_items: dict[str, tuple[str, str]] = {
            page_id: (title, glyph)
            for _section_name, items in NAVIGATION
            for page_id, title, glyph in items
        }
        for section_index, (section_name, items) in enumerate(NAVIGATION):
            if section_index:
                nav_layout.addSpacing(14)
            label = QLabel(section_name)
            label.setStyleSheet(
                f"color:{ForestTheme.MINT_100}; opacity:0.72; font-size:8pt; "
                f"font-weight:700; padding:4px 10px;"
            )
            nav_layout.addWidget(label)
            for page_id, title, glyph in items:
                button = QToolButton()
                button.setText(f"  {glyph}     {title}")
                button.setObjectName("nav")
                button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
                button.setFixedHeight(42)
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
                button.setStyleSheet(
                    f"""
                    QToolButton {{
                        text-align:left;
                        background:transparent;
                        color:{ForestTheme.MINT_100};
                        border:none;
                        border-radius:6px;
                        padding:0 10px;
                        font-size:10pt;
                        font-weight:500;
                    }}
                    QToolButton:hover {{
                        background:{ForestTheme.FOREST_800};
                        color:white;
                    }}
                    QToolButton:focus {{
                        border:1px solid {ForestTheme.MINT_100};
                    }}
                    QToolButton:checked {{
                        background:{ForestTheme.FOREST_700};
                        color:white;
                        font-weight:700;
                    }}
                    """
                )
                button.setCheckable(True)
                button.clicked.connect(lambda _checked=False, pid=page_id: self.navigate.emit(pid))
                nav_layout.addWidget(button)
                self._buttons[page_id] = button
        nav_layout.addStretch()
        scroll.setWidget(nav_container)
        root.addWidget(scroll, 1)
        self._collapsed = False
        self.set_active("overview")

    def set_active(self, page_id: str) -> None:
        for current_id, button in self._buttons.items():
            button.setChecked(current_id == page_id)

    def toggle(self) -> None:
        self.set_collapsed(not self._collapsed)

    def set_collapsed(self, collapsed: bool) -> None:
        self._collapsed = collapsed
        self.setFixedWidth(72 if collapsed else 236)
        brand = self.findChild(QLabel, "Brand")
        if brand is not None:
            brand.setVisible(not collapsed)
        self.toggle_button.setText("›" if collapsed else "‹")
        self.toggle_button.setToolTip("Expand sidebar" if collapsed else "Collapse sidebar")
        for page_id, button in self._buttons.items():
            title, glyph = self._navigation_items[page_id]
            button.setText(glyph if collapsed else f"  {glyph}     {title}")
            button.setToolTip(title if collapsed else "")

    def is_collapsed(self) -> bool:
        return self._collapsed
