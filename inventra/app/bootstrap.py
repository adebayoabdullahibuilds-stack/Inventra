import logging
from logging.handlers import RotatingFileHandler

from inventra.config.settings import Settings
from inventra.infrastructure.database.manager import DatabaseManager


def configure_logging(settings: Settings) -> None:
    settings.log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            RotatingFileHandler(
                settings.log_path,
                maxBytes=1_000_000,
                backupCount=3,
                encoding="utf-8",
            )
        ],
    )


def bootstrap(settings: Settings | None = None) -> DatabaseManager:
    application_settings = settings or Settings.from_environment()
    configure_logging(application_settings)
    database = DatabaseManager(application_settings.database_path)
    database.initialize()
    logging.getLogger(__name__).info("Database initialization completed")
    return database
