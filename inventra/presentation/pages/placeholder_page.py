from __future__ import annotations

from PySide6.QtWidgets import QVBoxLayout

from inventra.presentation.pages.base_page import PageFrame, SectionCard
from inventra.presentation.widgets.components import EmptyState, StatusBadge


class PlaceholderPage(PageFrame):
    def __init__(self, title: str, subtitle: str, parent=None) -> None:
        super().__init__(title, subtitle, parent)
        card = SectionCard("Module not yet available")
        empty = EmptyState(
            f"{title} is not implemented",
            "This placeholder is reserved for a future phase. No sample or mock data is shown.",
        )
        card.content_layout.addWidget(empty)
        card.content_layout.addWidget(StatusBadge("Phase 3 placeholder", "neutral"))
        self.main_area.addWidget(card)
