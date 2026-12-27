"""Desktop application entry point."""

import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from app.database import initialize_database
from app.interface import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Smart Email Reply Generator")

    try:
        initialize_database()
        window = MainWindow()
        window.show()

    except Exception as exc:
        QMessageBox.critical(
            None,
            "Startup Error",
            f"The application could not start:\n{exc}",
        )
        return 1

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())