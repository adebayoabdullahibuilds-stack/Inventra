import pytest

from inventra.infrastructure.database.manager import DatabaseManager
from inventra.infrastructure.repositories.sqlite_catalog_repositories import (
    SqliteCategoryRepository,
    SqliteProductRepository,
)


@pytest.fixture
def database(tmp_path):
    manager = DatabaseManager(tmp_path / "test.sqlite3")
    manager.initialize()
    return manager


@pytest.fixture
def repositories(database):
    return (
        SqliteCategoryRepository(database),
        SqliteProductRepository(database),
    )
