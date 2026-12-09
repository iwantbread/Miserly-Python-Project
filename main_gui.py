"""Entry point for the Miserly PySide6 application."""
# put me in terminal to run!: .\.venv\Scripts\python.exe .\main_gui.py
from contextlib import closing
from pathlib import Path
import sys

from PySide6.QtCore import QStandardPaths, QSysInfo
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QFrame, QMainWindow, QScrollArea, QScroller, QStackedWidget

PROJECT_ROOT = Path(__file__).resolve().parent
IS_MOBILE = sys.platform in ("android", "ios") or QSysInfo.productType() in ("android", "ios")

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import DatabaseModule as db
from ui import (
    APP_STYLESHEET,
    AuthAndOnboardingPage,
    LandingPage,
    WorkspacePage,
)

DB_PATH = str(PROJECT_ROOT / "SpendingApp.db")
ICON_PATH = PROJECT_ROOT / "ui" / "assets" / "miserly.png"


def app_database_path():
    if not getattr(sys, "frozen", False) and not IS_MOBILE:
        return DB_PATH
    folder = Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation))
    folder.mkdir(parents=True, exist_ok=True)
    return str(folder / "SpendingApp.db")


class MiserlyApp(QMainWindow):
    """Top-level window coordinating Landing, Auth, and Workspace screens."""

    def __init__(self, db_path: str = DB_PATH, compact=IS_MOBILE):
        super().__init__()

        self.setWindowTitle("Miserly — Spending & User Tracker")
        if not compact:
            self.resize(1100, 740)
        self.setStyleSheet(APP_STYLESHEET)

        with closing(db.get_connection(db_path)) as conn:
            db.create_tables(conn)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.landing_page = LandingPage(
            on_register_click=lambda: self._show_auth(self.auth_page.reg_fore),
            on_login_click=lambda: self._show_auth(self.auth_page.login_name),
            compact=compact,
        )
        self.auth_page = AuthAndOnboardingPage(
            on_back_landing=lambda: self.show_screen("landing"),
            on_user_ready=self._on_user_authenticated,
            db_path=db_path,
            compact=compact,
        )
        self.workspace_page = WorkspacePage(
            db_path=db_path,
            compact=compact,
            on_logout=self._logout,
        )

        self.screens = {}
        for name, page in (("landing", self.landing_page), ("auth", self.auth_page),
                           ("workspace", self.workspace_page)):
            if compact:
                scroll = QScrollArea()
                scroll.setFrameShape(QFrame.NoFrame)
                scroll.setWidgetResizable(True)
                scroll.setWidget(page)
                QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
                page = scroll
            self.screens[name] = page
            self.stack.addWidget(page)

        self.show_screen("landing")

    def show_screen(self, name: str):
        if name == "landing":
            self.auth_page.clear_login()
        if name in ("landing", "auth"):
            self.stack.setCurrentWidget(self.screens[name])

    def _show_auth(self, field):
        self.show_screen("auth")
        screen = self.screens["auth"]
        if isinstance(screen, QScrollArea):
            screen.ensureWidgetVisible(field)
        field.setFocus()

    def _on_user_authenticated(self, user_id: int):
        self.workspace_page.current_user_id = user_id
        self.workspace_page.refresh_workspace()
        self.stack.setCurrentWidget(self.screens["workspace"])

    def _logout(self):
        self.workspace_page.clear_session()
        self.show_screen("landing")


def main():
    if sys.argv[1:] == ["--install-shortcut"]:
        from desktop_shortcut import install_shortcut

        bundled = getattr(sys, "frozen", False)
        executable = Path(sys.executable)
        if sys.platform == "win32" and not bundled:
            executable = executable.with_name("pythonw.exe")
        script = None if bundled else Path(__file__).resolve()
        print(install_shortcut(executable, script, ICON_PATH))
        return 0

    app = QApplication(sys.argv)
    app.setApplicationName("Miserly")
    app.setDesktopFileName("miserly")
    app.setWindowIcon(QIcon(str(ICON_PATH)))
    window = MiserlyApp(app_database_path())
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
