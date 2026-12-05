import logging
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


LOGGER = logging.getLogger(__name__)
_MIGRATION_PATTERN = re.compile(r"^(\d{4})_[a-z0-9_]+\.sql$")


class DatabaseError(RuntimeError):
    """Base class for database initialization and configuration errors."""


class DatabaseInitializationError(DatabaseError):
    """Raised when the database cannot be initialized."""


class DatabaseConfigurationError(DatabaseError):
    """Raised when migration files or schema versions are invalid."""


class DatabaseManager:
    def __init__(
        self,
        path: Path,
        migrations_directory: Path | None = None,
    ) -> None:
        self.path = Path(path)
        self.migrations_directory = (
            migrations_directory or Path(__file__).with_name("migrations")
        )

    def initialize(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.connection() as connection:
                self._apply_migrations(connection)
        except (OSError, sqlite3.Error, DatabaseError):
            LOGGER.exception("Failed to initialize database at %s", self.path)
            raise

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(
            self.path,
            timeout=5.0,
            isolation_level=None,
        )
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 5000")
            if connection.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise DatabaseInitializationError(
                    "SQLite foreign-key enforcement could not be enabled."
                )
            yield connection
        finally:
            connection.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        with self.connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                yield connection
                connection.commit()
            except BaseException:
                connection.rollback()
                raise

    def _apply_migrations(self, connection: sqlite3.Connection) -> None:
        migration_files = self._migration_files()
        current_version = connection.execute("PRAGMA user_version").fetchone()[0]
        latest_version = migration_files[-1][0] if migration_files else 0
        if current_version > latest_version:
            raise DatabaseConfigurationError(
                f"Database schema version {current_version} is newer than "
                f"the supported version {latest_version}."
            )

        for expected_version, (version, migration_path) in enumerate(
            migration_files, start=1
        ):
            if version != expected_version:
                raise DatabaseConfigurationError(
                    f"Migration sequence has a gap before version {version}."
                )
            if version <= current_version:
                continue
            migration_sql = migration_path.read_text(encoding="utf-8")
            try:
                connection.executescript(
                    "BEGIN IMMEDIATE;\n"
                    f"{migration_sql}\n"
                    f"PRAGMA user_version = {version};\n"
                    "COMMIT;"
                )
            except sqlite3.Error:
                if connection.in_transaction:
                    connection.rollback()
                LOGGER.exception("Migration %s failed", migration_path.name)
                raise
            LOGGER.info("Applied database migration %s", migration_path.name)

    def _migration_files(self) -> list[tuple[int, Path]]:
        if not self.migrations_directory.is_dir():
            raise DatabaseConfigurationError(
                f"Migration directory does not exist: {self.migrations_directory}"
            )
        migrations: list[tuple[int, Path]] = []
        for path in self.migrations_directory.glob("*.sql"):
            match = _MIGRATION_PATTERN.fullmatch(path.name)
            if match is None:
                raise DatabaseConfigurationError(
                    f"Invalid migration filename: {path.name}"
                )
            migrations.append((int(match.group(1)), path))
        migrations.sort(key=lambda item: item[0])
        if not migrations:
            raise DatabaseConfigurationError("No database migrations were found.")
        return migrations
