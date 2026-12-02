"""Registration and existing user selection screen."""

from contextlib import closing

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import DatabaseModule as db


class AuthAndOnboardingPage(QWidget):
    """Dedicated screen for registering a new user or choosing an existing profile."""

    def __init__(self, on_back_landing, on_user_ready, db_path: str, parent=None):
        super().__init__(parent)
        self.db_path = db_path
        self.on_back_landing = on_back_landing
        self.on_user_ready = on_user_ready
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 26, 36, 26)
        layout.setSpacing(20)

        top_nav = QHBoxLayout()
        btn_back = QPushButton("← Back to Welcome")
        btn_back.setObjectName("ghostBtn")
        btn_back.clicked.connect(self.on_back_landing)

        heading = QLabel("Account Registration & Profile Selection")
        heading.setFont(QFont("Segoe UI", 20, QFont.Bold))

        top_nav.addWidget(btn_back)
        top_nav.addSpacing(12)
        top_nav.addWidget(heading)
        top_nav.addStretch()
        layout.addLayout(top_nav)

        columns = QHBoxLayout()
        columns.setSpacing(20)

        # Left card: Register new user
        reg_card = QFrame()
        reg_card.setObjectName("surfaceCard")
        reg_lay = QVBoxLayout(reg_card)
        reg_lay.setContentsMargins(24, 22, 24, 22)
        reg_lay.setSpacing(12)

        reg_title = QLabel("Register New User")
        reg_title.setObjectName("cardHeading")

        reg_hint = QLabel(
            "Names accept letters, hyphens, and apostrophes. Age must be 0–120 with a unique email."
        )
        reg_hint.setWordWrap(True)
        reg_hint.setObjectName("mutedText")

        form = QFormLayout()
        form.setSpacing(10)
        self.reg_fore = QLineEdit()
        self.reg_fore.setPlaceholderText("e.g. Vlad")
        self.reg_sur = QLineEdit()
        self.reg_sur.setPlaceholderText("e.g. Skubak")
        self.reg_age = QLineEdit()
        self.reg_age.setPlaceholderText("e.g. 20")
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("name@example.com")

        form.addRow("First Name:", self.reg_fore)
        form.addRow("Surname:", self.reg_sur)
        form.addRow("Age:", self.reg_age)
        form.addRow("Email:", self.reg_email)

        btn_register = QPushButton("Create & Continue")
        btn_register.setObjectName("primaryBtn")
        btn_register.clicked.connect(self._handle_register)

        reg_lay.addWidget(reg_title)
        reg_lay.addWidget(reg_hint)
        reg_lay.addLayout(form)
        reg_lay.addStretch()
        reg_lay.addWidget(btn_register)

        # Right card: Select existing user
        login_card = QFrame()
        login_card.setObjectName("surfaceCard")
        login_lay = QVBoxLayout(login_card)
        login_lay.setContentsMargins(24, 22, 24, 22)
        login_lay.setSpacing(12)

        login_title = QLabel("Continue with Existing User")
        login_title.setObjectName("cardHeading")

        login_hint = QLabel(
            "Select a registered user profile from SpendingApp.db to view and manage expenses."
        )
        login_hint.setWordWrap(True)
        login_hint.setObjectName("mutedText")

        self.existing_combo = QComboBox()
        self.existing_combo.setMinimumHeight(38)

        btn_continue = QPushButton("Open Workspace")
        btn_continue.setObjectName("primaryBtn")
        btn_continue.clicked.connect(self._handle_select_existing)

        login_lay.addWidget(login_title)
        login_lay.addWidget(login_hint)
        login_lay.addWidget(self.existing_combo)
        login_lay.addStretch()
        login_lay.addWidget(btn_continue)

        columns.addWidget(reg_card)
        columns.addWidget(login_card)
        layout.addLayout(columns)
        layout.addStretch()

    def refresh_users(self, active_user_id: int | None):
        """Reload existing users into the selection dropdown."""
        self.existing_combo.clear()
        with closing(db.get_connection(self.db_path)) as conn:
            users = db.fetch_all_users(conn)

        selected_idx = 0
        for idx, u in enumerate(users):
            label = f"#{u['id']} — {u['foreName']} {u['surName']} ({u['email']})"
            self.existing_combo.addItem(label, userData=u["id"])
            if u["id"] == active_user_id:
                selected_idx = idx

        if users:
            self.existing_combo.setCurrentIndex(selected_idx)
            self.existing_combo.setEnabled(True)
        else:
            self.existing_combo.addItem("No users found — register on the left", userData=None)
            self.existing_combo.setEnabled(False)

    def _handle_register(self):
        """Validate and register a new user via db.register_user()."""
        try:
            with closing(db.get_connection(self.db_path)) as conn:
                new_id = db.register_user(
                    conn,
                    self.reg_fore.text(),
                    self.reg_sur.text(),
                    self.reg_age.text(),
                    self.reg_email.text(),
                )
            self.reg_fore.clear()
            self.reg_sur.clear()
            self.reg_age.clear()
            self.reg_email.clear()
            self.on_user_ready(new_id)
        except (db.ValidationError, db.DuplicateError, ValueError) as exc:
            QMessageBox.warning(self, "Registration Error", str(exc))

    def _handle_select_existing(self):
        """Continue into the main workspace with the chosen user ID."""
        uid = self.existing_combo.currentData()
        if uid is None:
            QMessageBox.information(
                self,
                "No Account Selected",
                "Please register a new user on the left first.",
            )
            return
        self.on_user_ready(int(uid))