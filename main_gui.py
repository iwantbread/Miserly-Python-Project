"""Entry point for the Miserly PySide6 application."""

from contextlib import closing
from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget

# Resolve project root whether main_gui.py sits inside Miserly-Python-Project or its parent folder
HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE if (HERE / "DatabaseModule").exists() else HERE / "Miserly-Python-Project"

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


class MiserlyApp(QMainWindow):
    """Top-level window coordinating Landing, Auth, and Workspace screens."""

    def __init__(self, db_path: str = DB_PATH):
        super().__init__()
        self.db_path = db_path

        self.setWindowTitle("Miserly — Spending & User Tracker")
        self.resize(1100, 740)
        self.setStyleSheet(APP_STYLESHEET)

        with closing(db.get_connection(self.db_path)) as conn:
            db.create_tables(conn)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.landing_page = LandingPage(
            on_register_click=lambda: self.show_screen("auth"),
            on_login_click=lambda: self.show_screen("auth"),
            on_workspace_click=lambda: self.show_screen("workspace"),
        )
        self.auth_page = AuthAndOnboardingPage(
            on_back_landing=lambda: self.show_screen("landing"),
            on_user_ready=self._on_user_authenticated,
            db_path=self.db_path,
        )
        self.workspace_page = WorkspacePage(
            db_path=self.db_path,
            on_navigate=self.show_screen,
            on_data_changed=self.refresh_all,
        )

        self.stack.addWidget(self.landing_page)
        self.stack.addWidget(self.auth_page)
        self.stack.addWidget(self.workspace_page)

        self.refresh_all()
        self.stack.setCurrentWidget(self.landing_page)

    def show_screen(self, name: str):
        """Navigate between 'landing', 'auth', and 'workspace' screens."""
        self.refresh_all()
        if name == "landing":
            self.stack.setCurrentWidget(self.landing_page)
        elif name == "auth":
            self.stack.setCurrentWidget(self.auth_page)
        elif name == "workspace":
            self.stack.setCurrentWidget(self.workspace_page)

    def _on_user_authenticated(self, user_id: int):
        """Activate selected/registered user and switch to the workspace."""
        self.workspace_page.current_user_id = user_id
        self.refresh_all()
        self.stack.setCurrentWidget(self.workspace_page)

    def refresh_all(self):
        """Synchronize data across workspace, auth dropdown, and landing stats."""
        self.workspace_page.refresh_workspace()
        self.auth_page.refresh_users(self.workspace_page.current_user_id)

        with closing(db.get_connection(self.db_path)) as conn:
            all_users = db.fetch_all_users(conn)
            total_purchases = 0
            total_cents = 0
            for u in all_users:
                u_purchases = db.fetch_purchases(conn, u["id"])
                total_purchases += len(u_purchases)
                total_cents += sum(int(p["amount_cents"]) for p in u_purchases)

        self.landing_page.update_summary(
            user_count=len(all_users),
            purchase_count=total_purchases,
            total_cents=total_cents,
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MiserlyApp()
    window.show()
    sys.exit(app.exec())