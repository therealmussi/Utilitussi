import sys

from PySide6.QtWidgets import QApplication

from surveypilot.db import Database
from surveypilot.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("SurveyPilot")
    app.setOrganizationName("SurveyPilot")
    db = Database()
    window = MainWindow(db)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
