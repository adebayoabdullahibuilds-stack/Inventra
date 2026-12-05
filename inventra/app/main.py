import logging
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from inventra.app.bootstrap import bootstrap
from inventra.application.services.dashboard_service import DashboardService
from inventra.infrastructure.repositories.sqlite_dashboard_repository import (
    SqliteDashboardRepository,
)
from inventra.presentation.theme import apply_theme
from inventra.presentation.windows.main_window import MainWindow


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Inventra")
    app.setOrganizationName("Inventra")
    app.setApplicationDisplayName("Inventra")
    apply_theme(app)

    try:
        database = bootstrap()
        logging.getLogger(__name__).info(
            "Inventra database is ready at %s", database.path
        )
        dashboard_service = DashboardService(SqliteDashboardRepository(database))
        window = MainWindow(dashboard_service)
        window.show()
        return app.exec()
    except Exception:
        logging.getLogger(__name__).exception("Inventra could not start")
        message = QMessageBox()
        message.setIcon(QMessageBox.Icon.Critical)
        message.setWindowTitle("Inventra could not start")
        message.setText("The database could not be initialized.")
        message.setInformativeText(
            "Check application permissions and available disk space, then restart Inventra."
        )
        message.exec()
        return 1
