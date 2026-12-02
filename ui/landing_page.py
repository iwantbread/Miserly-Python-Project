"""Welcome / Landing page shown at startup."""

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .styles import format_euros


class LandingPage(QWidget):
    """Welcome screen with hero banner, feature cards, and live DB summary."""

    def __init__(self, on_register_click, on_login_click, on_workspace_click, parent=None):
        super().__init__(parent)
        self._build_ui(on_register_click, on_login_click, on_workspace_click)

    def _build_ui(self, on_register_click, on_login_click, on_workspace_click):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 30, 36, 30)
        layout.setSpacing(22)

        # Hero banner
        hero = QFrame()
        hero.setObjectName("heroCard")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(34, 30, 34, 30)
        hero_layout.setSpacing(12)

        badge = QLabel("PERSONAL FINANCE & SPENDING TRACKER")
        badge.setObjectName("badgeLabel")

        title = QLabel("Welcome to Miserly")
        title.setObjectName("heroTitle")

        subtitle = QLabel(
            "Track daily purchases in euros with cent-level accuracy, inspect monthly "
            "spending totals, and manage user profiles backed by SQLite."
        )
        subtitle.setWordWrap(True)
        subtitle.setObjectName("heroSubtitle")

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        btn_get_started = QPushButton("Create Account (Register)")
        btn_get_started.setObjectName("primaryBtn")
        btn_get_started.clicked.connect(on_register_click)

        btn_select_user = QPushButton("Select Existing User")
        btn_select_user.setObjectName("ghostBtn")
        btn_select_user.clicked.connect(on_login_click)

        btn_open_app = QPushButton("Open Dashboard →")
        btn_open_app.setObjectName("ghostBtn")
        btn_open_app.clicked.connect(on_workspace_click)

        btn_row.addWidget(btn_get_started)
        btn_row.addWidget(btn_select_user)
        btn_row.addWidget(btn_open_app)
        btn_row.addStretch()

        hero_layout.addWidget(badge)
        hero_layout.addWidget(title)
        hero_layout.addWidget(subtitle)
        hero_layout.addSpacing(8)
        hero_layout.addLayout(btn_row)
        layout.addWidget(hero)

        # Feature cards row
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)

        cards_row.addWidget(
            self._make_feature_card(
                "01 · User Onboarding",
                "Register new accounts with strict validation for names, age, and unique email addresses.",
            )
        )
        cards_row.addWidget(
            self._make_feature_card(
                "02 · Expense CRUD",
                "Record items, quantities, dates, and locations; edit or remove entries safely.",
            )
        )
        cards_row.addWidget(
            self._make_feature_card(
                "03 · Monthly Breakdown",
                "View aggregated monthly totals and compare spending across months at a glance.",
            )
        )
        layout.addLayout(cards_row)

        # Live DB summary strip
        summary_frame = QFrame()
        summary_frame.setObjectName("surfaceCard")
        summary_layout = QHBoxLayout(summary_frame)
        summary_layout.setContentsMargins(20, 14, 20, 14)

        self.db_status_label = QLabel("SQLite database ready")
        self.db_status_label.setStyleSheet("color: #1e293b; font-weight: 600;")
        summary_layout.addWidget(self.db_status_label)
        summary_layout.addStretch()

        layout.addWidget(summary_frame)
        layout.addStretch()

    def _make_feature_card(self, heading: str, description: str) -> QFrame:
        card = QFrame()
        card.setObjectName("surfaceCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(8)

        lbl_title = QLabel(heading)
        lbl_title.setObjectName("cardHeading")

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setObjectName("mutedText")

        lay.addWidget(lbl_title)
        lay.addWidget(lbl_desc)
        lay.addStretch()
        return card

    def update_summary(self, user_count: int, purchase_count: int, total_cents: int):
        """Refresh live database summary text on the landing screen."""
        self.db_status_label.setText(
            f"SQLite Connected · {user_count} user(s) · {purchase_count} purchase(s) · "
            f"Total recorded: {format_euros(total_cents)}"
        )