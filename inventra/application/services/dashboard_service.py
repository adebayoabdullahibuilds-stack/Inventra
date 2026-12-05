from __future__ import annotations

from typing import Protocol

from inventra.application.repositories import DashboardSnapshot


class DashboardRepository(Protocol):
    def snapshot(self) -> DashboardSnapshot: ...


class DashboardService:
    def __init__(self, repository: DashboardRepository) -> None:
        self._repository = repository

    def get_snapshot(self) -> DashboardSnapshot:
        return self._repository.snapshot()
