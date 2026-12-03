"""Registration and password login screen."""

from contextlib import closing

from PySide6.QtWidgets import (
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
    """Dedicated screen for registering a new user or logging in."""

    def __init__(self, on_back_landing, on_user_ready, db_path: str, parent=None, *, compact=False):
        super().__init__(parent)
        self.db_path = db_path
        self.on_back_landing = on_back_landing
        self.on_user_ready = on_user_ready
        self._build_ui(compact)

    def _build_ui(self, compact):
        layout = QVBoxLayout(self)
        margin = 10 if compact else 36
        layout.setContentsMargins(margin, 20, margin, 20)
        layout.setSpacing(20)

        top_nav = QHBoxLayout()
        btn_back = QPushButton("← Welcome" if compact else "← Back to Welcome")
        btn_back.setObjectName("ghostBtn")
        btn_back.clicked.connect(self.on_back_landing)

        heading = QLabel("Miserly")
        heading.setObjectName("brand")

        top_nav.addWidget(btn_back)
        top_nav.addSpacing(12)
        top_nav.addWidget(heading)
        top_nav.addStretch()
        layout.addLayout(top_nav)

        columns = QVBoxLayout() if compact else QHBoxLayout()
        columns.setSpacing(16)

        # Left card: Register new user
        reg_card = QFrame()
        reg_card.setObjectName("surfaceCard")
        reg_lay = QVBoxLayout(reg_card)
        card_margin = 14 if compact else 24
        reg_lay.setContentsMargins(card_margin, 22, card_margin, 22)
        reg_lay.setSpacing(12)

        reg_title = QLabel("Create an account")
        reg_title.setObjectName("pageHeading")

        reg_hint = QLabel(
            "Use a unique email and a password of 8–128 characters."
        )
        reg_hint.setWordWrap(True)
        reg_hint.setObjectName("mutedText")

        form = QFormLayout()
        form.setSpacing(10)
        if compact:
            form.setRowWrapPolicy(QFormLayout.WrapAllRows)
        self.reg_fore = QLineEdit()
        self.reg_fore.setPlaceholderText("e.g. Vlad")
        self.reg_sur = QLineEdit()
        self.reg_sur.setPlaceholderText("e.g. Skubak")
        self.reg_age = QLineEdit()
        self.reg_age.setPlaceholderText("e.g. 20")
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("name@example.com")

        self.reg_password = QLineEdit()
        self.reg_password.setEchoMode(QLineEdit.Password)

        form.addRow("First Name:", self.reg_fore)
        form.addRow("Surname:", self.reg_sur)
        form.addRow("Age:", self.reg_age)
        form.addRow("Email:", self.reg_email)
        form.addRow("Password:", self.reg_password)

        btn_register = QPushButton("Create Account")
        btn_register.setObjectName("primaryBtn")
        btn_register.clicked.connect(self._handle_register)

        reg_lay.addWidget(reg_title)
        reg_lay.addWidget(reg_hint)
        reg_lay.addLayout(form)
        reg_lay.addStretch()
        reg_lay.addWidget(btn_register)

        # Right card: Log in
        login_card = QFrame()
        login_card.setObjectName("loginCard")
        login_lay = QVBoxLayout(login_card)
        login_lay.setContentsMargins(card_margin, 22, card_margin, 22)
        login_lay.setSpacing(12)

        login_title = QLabel("Log In")
        login_title.setObjectName("pageHeading")

        self.login_name = QLineEdit()
        self.login_name.setPlaceholderText("Email or Admin")
        self.login_password = QLineEdit()
        self.login_password.setEchoMode(QLineEdit.Password)
        self.login_password.returnPressed.connect(self._handle_login)

        login_form = QFormLayout()
        login_form.setSpacing(10)
        if compact:
            login_form.setRowWrapPolicy(QFormLayout.WrapAllRows)
        login_form.addRow("Email or Admin:", self.login_name)
        login_form.addRow("Password:", self.login_password)

        btn_continue = QPushButton("Log In")
        btn_continue.setObjectName("primaryBtn")
        btn_continue.clicked.connect(self._handle_login)

        login_lay.addWidget(login_title)
        login_lay.addLayout(login_form)
        login_lay.addStretch()
        login_lay.addWidget(btn_continue)

        if compact:
            columns.addWidget(login_card)
            columns.addWidget(reg_card)
        else:
            columns.addWidget(reg_card, 1)
            columns.addWidget(login_card, 1)
        layout.addLayout(columns)
        layout.addStretch()

    def clear_login(self):
        self.login_name.clear()
        self.login_password.clear()
        self.reg_password.clear()

    def _handle_register(self):
        """Validate and register a new user via db.register_user()."""
        try:
            with closing(db.get_connection(self.db_path)) as conn:
                db.register_user(
                    conn,
                    self.reg_fore.text(),
                    self.reg_sur.text(),
                    self.reg_age.text(),
                    self.reg_email.text(),
                    self.reg_password.text(),
                )
            self.reg_fore.clear()
            self.reg_sur.clear()
            self.reg_age.clear()
            self.login_name.setText(self.reg_email.text())
            self.reg_email.clear()
            self.reg_password.clear()
            self.login_password.clear()
            self.login_password.setFocus()
            QMessageBox.information(self, "Account Created", "Log in with your new password.")
        except (db.ValidationError, db.DuplicateError, ValueError) as exc:
            QMessageBox.warning(self, "Registration Error", str(exc))

    def _handle_login(self):
        password = self.login_password.text()
        self.login_password.clear()
        try:
            with closing(db.get_connection(self.db_path)) as conn:
                user = db.authenticate_user(conn, self.login_name.text(), password)
        except db.ValidationError as exc:
            QMessageBox.warning(self, "Login Error", str(exc))
            return

        if user is None:
            QMessageBox.warning(self, "Login Error", "Incorrect login or password.")
            return

        self.clear_login()
        self.on_user_ready(user["id"])
