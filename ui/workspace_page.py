"""Workspace for purchases, reports, and account details."""

from contextlib import closing
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QScroller,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import DatabaseModule as db
import reports_analytics
from DatabaseModule import validation as db_val

import spending_tracker as st

from .dialogs import EditPurchaseDialog, EditUserDialog
from .styles import format_euros


class WorkspacePage(QWidget):
    """Main workspace for the signed-in user."""

    def __init__(self, db_path: str, on_logout, parent=None, *, compact=False):
        super().__init__(parent)
        self.db_path = db_path
        self.on_logout = on_logout
        self.current_user_id: int | None = None
        self.compact = compact
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        margin = 8 if self.compact else 26
        layout.setContentsMargins(margin, 12, margin, 18)
        layout.setSpacing(14)

        # Navigation header
        top_bar = QHBoxLayout()
        if self.compact:
            top_bar.setSpacing(8)
        btn_logout = QPushButton("Log out")
        btn_logout.setObjectName("ghostBtn")
        btn_logout.clicked.connect(self._confirm_logout)

        brand = QLabel("Miserly")
        brand.setObjectName("brand")

        top_bar.addWidget(brand)
        top_bar.addStretch()

        self.active_user_label = QLabel()
        self.active_user_label.setObjectName("accountLabel")
        if not self.compact:
            top_bar.addWidget(self.active_user_label)

        btn_reload = QPushButton("Refresh")
        btn_reload.setObjectName("secondaryBtn")
        btn_reload.clicked.connect(self.refresh_workspace)
        top_bar.addWidget(btn_reload)
        top_bar.addWidget(btn_logout)

        layout.addLayout(top_bar)
        if self.compact:
            self.active_user_label.setWordWrap(True)
            layout.addWidget(self.active_user_label)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        if self.compact:
            self.tabs.tabBar().setStyleSheet("QTabBar::tab { padding: 9px 10px; }")
        self.tab_expenses = QWidget()
        self.tab_monthly = QWidget()
        self.tab_reports = QWidget()
        self.tab_users = QWidget()
        self.tab_profile = QWidget()

        self.tabs.addTab(self.tab_expenses, "Expenses")
        self.tabs.addTab(self.tab_monthly, "Monthly" if self.compact else "Monthly Totals")
        self.tabs.addTab(self.tab_reports, "Reports")
        self.tabs.addTab(self.tab_users, "Users")
        self.tabs.addTab(self.tab_profile, "Profile" if self.compact else "My Profile")

        self._build_expenses_tab()
        self._build_monthly_tab()
        self._build_reports_tab()
        self._build_users_tab()
        self._build_profile_tab()

        if self.compact:
            for table in (self.purchases_table, self.monthly_table, self.users_table):
                table.setMinimumHeight(190)
                QScroller.grabGesture(table.viewport(), QScroller.TouchGesture)
        layout.addWidget(self.tabs)

    def _build_expenses_tab(self):
        layout = QVBoxLayout(self.tab_expenses)
        margin = 10 if self.compact else 16
        layout.setContentsMargins(margin, 16, margin, 16)
        layout.setSpacing(14)

        # KPI cards
        kpi_row = QGridLayout()
        kpi_row.setSpacing(12)
        self.kpi_total_val, card_total = self._make_kpi_card("Total Spent", accent=True)
        self.kpi_count_val, card_count = self._make_kpi_card("Purchases")
        self.kpi_avg_val, card_avg = self._make_kpi_card("Average Purchase")
        if self.compact:
            kpi_row.addWidget(card_total, 0, 0, 1, 2)
            kpi_row.addWidget(card_count, 1, 0)
            kpi_row.addWidget(card_avg, 1, 1)
        else:
            kpi_row.addWidget(card_total, 0, 0)
            kpi_row.addWidget(card_count, 0, 1)
            kpi_row.addWidget(card_avg, 0, 2)
        layout.addLayout(kpi_row)

        # Add purchase card
        form_card = QFrame()
        form_card.setObjectName("surfaceCard")
        form_grid = QGridLayout(form_card)
        form_grid.setContentsMargins(14, 12, 14, 12)
        form_grid.setSpacing(10)

        self.p_item = QLineEdit()
        self.p_item.setPlaceholderText("e.g. Groceries, Coffee")
        self.p_amount = QLineEdit()
        self.p_amount.setPlaceholderText("e.g. 12.50")
        self.p_qty = QSpinBox()
        self.p_qty.setRange(1, 1_000_000)
        self.p_qty.setValue(1)
        self.p_date = QLineEdit()
        self.p_date.setPlaceholderText("YYYY-MM-DD (blank = today)")
        self.p_loc = QLineEdit()
        self.p_loc.setPlaceholderText("Location (optional)")

        btn_add = QPushButton("+ Add Purchase")
        btn_add.setObjectName("primaryBtn")
        btn_add.clicked.connect(self._handle_add_purchase)

        form_title = QLabel("New purchase")
        form_title.setObjectName("cardHeading")
        fields = (("Item", self.p_item), ("Unit price (€)", self.p_amount),
                  ("Qty", self.p_qty), ("Date", self.p_date), ("Location", self.p_loc))
        if self.compact:
            form_grid.addWidget(form_title, 0, 0, 1, 2)
            for row, (label, field) in enumerate(fields, start=1):
                form_grid.addWidget(QLabel(label), row, 0)
                form_grid.addWidget(field, row, 1)
            form_grid.addWidget(btn_add, 6, 0, 1, 2)
        else:
            form_grid.addWidget(form_title, 0, 0, 1, 6)
            for index, (label, field) in enumerate(fields):
                row, column = divmod(index, 3)
                form_grid.addWidget(QLabel(label), row + 1, column * 2)
                form_grid.addWidget(field, row + 1, column * 2 + 1)
            form_grid.addWidget(btn_add, 2, 4, 1, 2)

        self.purchase_total = QLabel()
        self.purchase_total.setObjectName("mutedText")
        form_grid.addWidget(self.purchase_total, 7 if self.compact else 3, 0, 1, 2)
        self.p_amount.textChanged.connect(self._update_purchase_total)
        self.p_qty.valueChanged.connect(self._update_purchase_total)
        self._update_purchase_total()

        layout.addWidget(form_card)

        # Purchases table
        self.purchases_table = QTableWidget(0, 6)
        self.purchases_table.setHorizontalHeaderLabels(
            ["ID", "Date", "Item", "Location", "Qty", "Total"]
        )
        self.purchases_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        if self.compact:
            self.purchases_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Interactive)
            self.purchases_table.setColumnWidth(2, 150)
        self.purchases_table.verticalHeader().setVisible(False)
        self.purchases_table.setAlternatingRowColors(True)
        self.purchases_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.purchases_table.setSelectionMode(QTableWidget.SingleSelection)
        self.purchases_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.purchases_table.setShowGrid(False)
        self.purchases_empty = self._empty_state("No purchases yet. Add one above to get started.")
        layout.addWidget(self.purchases_table, 1)
        layout.addWidget(self.purchases_empty, 1)

        # Table row actions
        actions = QHBoxLayout()
        btn_edit = QPushButton("Edit" if self.compact else "Edit Selected")
        btn_edit.setObjectName("secondaryBtn")
        btn_edit.clicked.connect(self._handle_edit_purchase)

        btn_del = QPushButton("Delete" if self.compact else "Delete Selected")
        btn_del.setObjectName("dangerBtn")
        btn_del.clicked.connect(self._handle_delete_purchase)

        actions.addStretch()
        actions.addWidget(btn_edit)
        actions.addWidget(btn_del)
        layout.addLayout(actions)

    def _build_monthly_tab(self):
        layout = QVBoxLayout(self.tab_monthly)
        margin = 10 if self.compact else 16
        layout.setContentsMargins(margin, 16, margin, 16)
        layout.setSpacing(12)

        summary = QHBoxLayout()
        self.month_count, month_count_card = self._make_kpi_card("Tracked Months" if self.compact else "Months with Purchases")
        self.peak_month, peak_month_card = self._make_kpi_card("Peak Month" if self.compact else "Highest Monthly Total", accent=True)
        summary.addWidget(month_count_card)
        summary.addWidget(peak_month_card)
        layout.addLayout(summary)

        self.monthly_table = QTableWidget(0, 3)
        self.monthly_table.setHorizontalHeaderLabels(["Month", "Total Spent", "Share of Peak Month"])
        self.monthly_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        if self.compact:
            self.monthly_table.setColumnWidth(0, 66)
            self.monthly_table.setColumnWidth(1, 82)
            self.monthly_table.horizontalHeaderItem(2).setText("Share of Peak")
        self.monthly_table.verticalHeader().setVisible(False)
        self.monthly_table.setAlternatingRowColors(True)
        self.monthly_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.monthly_table.setShowGrid(False)
        self.monthly_empty = self._empty_state("Monthly totals will appear after you add a purchase.")
        layout.addWidget(self.monthly_table, 1)
        layout.addWidget(self.monthly_empty, 1)

    def _build_reports_tab(self):
        layout = QVBoxLayout(self.tab_reports)
        margin = 10 if self.compact else 16
        layout.setContentsMargins(margin, 16, margin, 16)
        layout.setSpacing(12)

        title = QLabel("Weekly spending")
        title.setObjectName("pageHeading")
        layout.addWidget(title)
        self.report_period = QLabel()
        self.report_period.setObjectName("mutedText")
        layout.addWidget(self.report_period)

        cards = QGridLayout()
        cards.setSpacing(12)
        self.report_values = {}
        columns = 2 if self.compact else 3
        for index, label in enumerate(("This Week", "Last Week", "Weekly Change",
                                       "Purchases This Week", "Daily Average")):
            value, card = self._make_kpi_card(label, accent=index == 0)
            self.report_values[label] = value
            row, column = divmod(index, columns)
            cards.addWidget(card, row, column)
            cards.setColumnStretch(column, 1)
        layout.addLayout(cards)

        note = QLabel("Weeks run Monday to Sunday. The daily average divides this week's total by seven.")
        note.setObjectName("mutedText")
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addStretch()

    def _build_users_tab(self):
        layout = QVBoxLayout(self.tab_users)
        margin = 10 if self.compact else 16
        layout.setContentsMargins(margin, 16, margin, 16)
        layout.setSpacing(12)

        self.user_registration = QFrame()
        self.user_registration.setObjectName("surfaceCard")
        registration = QVBoxLayout(self.user_registration)
        registration.setContentsMargins(14, 12, 14, 12)
        title = QLabel("Add a user")
        title.setObjectName("cardHeading")
        registration.addWidget(title)
        reg_layout = QGridLayout()
        registration.addLayout(reg_layout)
        self.u_fore = QLineEdit()
        self.u_fore.setPlaceholderText("First name")
        self.u_sur = QLineEdit()
        self.u_sur.setPlaceholderText("Surname")
        self.u_age = QLineEdit()
        self.u_age.setPlaceholderText("Age")
        self.u_age.setMaximumWidth(80)
        self.u_email = QLineEdit()
        self.u_email.setPlaceholderText("name@example.com")

        self.u_password = QLineEdit()
        self.u_password.setPlaceholderText("Password")
        self.u_password.setEchoMode(QLineEdit.Password)
        self.u_role = QComboBox()
        self.u_role.addItem("Ordinary user", False)
        self.u_role.addItem("Admin", True)

        btn_reg = QPushButton("+ Register User")
        btn_reg.setObjectName("primaryBtn")
        btn_reg.clicked.connect(self._handle_register_user)

        fields = (self.u_fore, self.u_sur, self.u_age, self.u_email, self.u_password, self.u_role)
        columns = 2 if self.compact else 7
        for index, field in enumerate(fields):
            row, column = divmod(index, columns)
            reg_layout.addWidget(field, row, column)
        if self.compact:
            reg_layout.addWidget(btn_reg, 3, 0, 1, 2)
        else:
            reg_layout.addWidget(btn_reg, 0, 6)
        layout.addWidget(self.user_registration)

        self.user_search = QWidget()
        search_layout = QHBoxLayout(self.user_search)
        search_layout.setContentsMargins(0, 0, 0, 0)
        self.u_search = QLineEdit()
        self.u_search.setPlaceholderText("Search by email or surname (blank = show all users)")
        btn_search = QPushButton("Search")
        btn_search.setObjectName("secondaryBtn")
        btn_search.clicked.connect(self.refresh_users_table)
        search_layout.addWidget(self.u_search)
        search_layout.addWidget(btn_search)
        layout.addWidget(self.user_search)

        self.users_table = QTableWidget(0, 6)
        self.users_table.setHorizontalHeaderLabels(["ID", "First Name", "Surname", "Age", "Email", "Role"])
        self.users_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.users_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        if self.compact:
            self.users_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Interactive)
            self.users_table.setColumnWidth(4, 210)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.users_table.setSelectionMode(QTableWidget.SingleSelection)
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.users_table.setShowGrid(False)
        self.users_empty = self._empty_state("No matching users.")
        layout.addWidget(self.users_table, 1)
        layout.addWidget(self.users_empty, 1)

        self.user_actions = QWidget()
        u_actions = QHBoxLayout(self.user_actions)
        u_actions.setContentsMargins(0, 0, 0, 0)
        btn_u_edit = QPushButton("Edit User")
        btn_u_edit.setObjectName("secondaryBtn")
        btn_u_edit.clicked.connect(self._handle_edit_user)

        btn_u_del = QPushButton("Delete User")
        btn_u_del.setObjectName("dangerBtn")
        btn_u_del.clicked.connect(self._handle_delete_user)

        u_actions.addStretch()
        u_actions.addWidget(btn_u_edit)
        u_actions.addWidget(btn_u_del)
        layout.addWidget(self.user_actions)

    def _build_profile_tab(self):
        layout = QVBoxLayout(self.tab_profile)
        margin = 10 if self.compact else 20
        layout.setContentsMargins(margin, 20, margin, 20)
        layout.setSpacing(16)

        identity = QFrame()
        identity.setObjectName("identityCard")
        identity_layout = QHBoxLayout(identity)
        identity_layout.setContentsMargins(24, 21, 24, 21)
        identity_layout.setSpacing(16)

        self.profile_initials = QLabel()
        self.profile_initials.setObjectName("avatar")
        self.profile_initials.setFixedSize(60, 60)
        self.profile_initials.setAlignment(Qt.AlignCenter)
        identity_layout.addWidget(self.profile_initials)

        name_and_role = QVBoxLayout()
        name_and_role.setSpacing(4)
        self.profile_name = QLabel()
        self.profile_name.setObjectName("profileName")
        self.profile_name.setWordWrap(True)
        self.profile_role = QLabel()
        self.profile_role.setObjectName("profileRole")
        name_and_role.addWidget(self.profile_name)
        name_and_role.addWidget(self.profile_role)
        identity_layout.addLayout(name_and_role, 1)
        layout.addWidget(identity)

        details = QFrame()
        details.setObjectName("surfaceCard")
        details_layout = QVBoxLayout(details)
        details_layout.setContentsMargins(24, 20, 24, 20)
        details_layout.setSpacing(14)

        title = QLabel("Account details")
        title.setObjectName("cardHeading")
        details_layout.addWidget(title)
        fields = QGridLayout()
        fields.setVerticalSpacing(12)
        fields.setHorizontalSpacing(28)
        self.profile_fields = {}
        for row, (key, title) in enumerate((("email", "Email"), ("age", "Age"), ("id", "User ID"))):
            label = QLabel(title)
            label.setObjectName("mutedText")
            value = QLabel()
            value.setTextFormat(Qt.PlainText)
            value.setTextInteractionFlags(Qt.TextSelectableByMouse)
            value.setWordWrap(True)
            fields.addWidget(label, row, 0)
            fields.addWidget(value, row, 1)
            self.profile_fields[key] = value
        fields.setColumnStretch(1, 1)
        details_layout.addLayout(fields)

        edit = QPushButton("Edit Profile")
        edit.setObjectName("primaryBtn")
        edit.clicked.connect(self._handle_edit_active_user)
        details_layout.addWidget(edit, alignment=Qt.AlignLeft)
        layout.addWidget(details)
        layout.addStretch()

    def _empty_state(self, text):
        label = QLabel(text)
        label.setObjectName("emptyState")
        label.setAlignment(Qt.AlignCenter)
        label.setWordWrap(True)
        return label

    def _make_kpi_card(self, label_text: str, accent: bool = False) -> tuple[QLabel, QFrame]:
        card = QFrame()
        card.setObjectName("kpiAccentCard" if accent else "kpiCard")
        lay = QVBoxLayout(card)
        margin = 10 if self.compact else 16
        lay.setContentsMargins(margin, 14, margin, 14)
        lay.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setObjectName("kpiLabel")

        val = QLabel("—")
        val.setObjectName("kpiAccentValue" if accent else "kpiValue")
        if self.compact:
            lbl.setWordWrap(True)
            val.setStyleSheet("font-size: 22px;")

        lay.addWidget(lbl)
        lay.addWidget(val)
        return val, card

    def _make_table_item(self, text: str, align_right: bool = False, bold: bool = False) -> QTableWidgetItem:
        item = QTableWidgetItem(text)
        if bold:
            font = item.font()
            font.setBold(True)
            item.setFont(font)
        if align_right:
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        else:
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        return item

    def _confirm_logout(self):
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Log out")
        dialog.setText("Are you sure you want to log out?")
        logout = dialog.addButton("Log out", QMessageBox.AcceptRole)
        logout.setObjectName("ghostBtn")
        cancel = dialog.addButton("Cancel", QMessageBox.RejectRole)
        cancel.setObjectName("dangerBtn")
        dialog.setDefaultButton(cancel)
        dialog.exec()
        if dialog.clickedButton() is logout:
            self.on_logout()

    def clear_session(self):
        self.current_user_id = None
        for field in (self.p_item, self.p_amount, self.p_date, self.p_loc,
                      self.u_fore, self.u_sur, self.u_age, self.u_email, self.u_password, self.u_search):
            field.clear()
        self.p_qty.setValue(1)
        self.u_role.setCurrentIndex(0)
        self.tabs.setCurrentIndex(0)
        self.refresh_workspace()

    def _current_user(self):
        if self.current_user_id is None:
            return None
        with closing(db.get_connection(self.db_path)) as conn:
            return db.get_user(conn, self.current_user_id)

    def _is_admin(self):
        user = self._current_user()
        return bool(user and user["is_admin"])

    def refresh_workspace(self):
        if self.current_user_id is not None and self._current_user() is None:
            self.on_logout()
            return
        self.refresh_users_table()
        self.refresh_purchases_and_monthly()
        self.refresh_profile_card()

    def refresh_purchases_and_monthly(self):
        purchases, totals = [], []
        today = date.today()
        summary = {"total_spent": 0, "number_of_purchases": 0, "average_daily": 0}
        comparison = {"last_week": 0, "difference": 0}
        if self.current_user_id is not None:
            with closing(db.get_connection(self.db_path)) as conn:
                purchases = st.get_purchases(conn, self.current_user_id)
                totals = db.monthly_totals(conn, self.current_user_id)
                summary = reports_analytics.weekly_spending_summary(conn, self.current_user_id, today=today)
                comparison = reports_analytics.compare_weekly_spending(conn, self.current_user_id, today=today)
        self._refresh_reports(today, summary, comparison)

        self.purchases_table.setVisible(bool(purchases))
        self.purchases_empty.setVisible(not purchases)
        self.monthly_table.setVisible(bool(totals))
        self.monthly_empty.setVisible(not totals)

        total_cents = int(st.basket_total(purchases) * 100)
        count = len(purchases)
        avg_cents = round(total_cents / count) if count else 0

        self.kpi_total_val.setText(format_euros(total_cents))
        self.kpi_count_val.setText(str(count))
        self.kpi_avg_val.setText(format_euros(avg_cents))

        self.purchases_table.setRowCount(count)
        for row_idx, p in enumerate(purchases):
            self.purchases_table.setRowHeight(row_idx, 39)
            self.purchases_table.setItem(
                row_idx, 0, self._make_table_item(str(p.purchase_id), align_right=True)
            )
            self.purchases_table.setItem(
                row_idx, 1, self._make_table_item(p.date.isoformat())
            )
            self.purchases_table.setItem(
                row_idx, 2, self._make_table_item(str(p.item), bold=True)
            )
            self.purchases_table.setItem(
                row_idx, 3, self._make_table_item(str(p.store or "—"))
            )
            self.purchases_table.setItem(
                row_idx, 4, self._make_table_item(str(p.quantity), align_right=True)
            )
            self.purchases_table.setItem(
                row_idx, 5, self._make_table_item(
                    format_euros(int(p.calculate_total() * 100)),
                    align_right=True,
                    bold=True
                )
            )

        max_cents = max((int(m["total_cents"] or 0) for m in totals), default=0)
        self.month_count.setText(str(len(totals)))
        self.peak_month.setText(format_euros(max_cents))
        self.monthly_table.setRowCount(len(totals))
        for row_idx, m in enumerate(totals):
            self.monthly_table.setRowHeight(row_idx, 42)
            m_cents = int(m["total_cents"] or 0)
            pct = round((m_cents / max(max_cents, 1)) * 100)

            self.monthly_table.setItem(
                row_idx, 0, self._make_table_item(str(m["month"]), bold=True)
            )
            self.monthly_table.setItem(
                row_idx, 1, self._make_table_item(
                    format_euros(m_cents), align_right=True, bold=True
                )
            )

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(pct)
            bar.setTextVisible(False)
            bar.setFixedHeight(10)
            bar_cell = QWidget()
            bar_layout = QHBoxLayout(bar_cell)
            bar_layout.setContentsMargins(10, 0, 12, 0)
            bar_layout.addWidget(bar, 1)
            percentage = QLabel(f"{pct}%")
            percentage.setMinimumWidth(38)
            percentage.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            bar_layout.addWidget(percentage)
            self.monthly_table.setCellWidget(row_idx, 2, bar_cell)

    def _refresh_reports(self, today, summary, comparison):
        start, end = reports_analytics.week_bounds(today)
        self.report_period.setText(f"{start:%d %b} – {end:%d %b %Y}")
        change = comparison["difference"]
        sign = "+" if change > 0 else "−" if change < 0 else ""
        self.report_values["This Week"].setText(f"€{summary['total_spent']:,.2f}")
        self.report_values["Last Week"].setText(f"€{comparison['last_week']:,.2f}")
        self.report_values["Weekly Change"].setText(f"{sign}€{abs(change):,.2f}")
        self.report_values["Purchases This Week"].setText(str(summary["number_of_purchases"]))
        self.report_values["Daily Average"].setText(f"€{summary['average_daily']:,.2f}")

    def refresh_users_table(self):
        is_admin = self._is_admin()
        self.user_registration.setVisible(is_admin)
        self.user_search.setVisible(is_admin)
        self.user_actions.setVisible(is_admin)
        self.users_table.setColumnHidden(5, not is_admin)
        if self.current_user_id is None:
            self.users_table.setRowCount(0)
            self.users_empty.hide()
            return

        query_text = self.u_search.text().strip() if is_admin else ""
        with closing(db.get_connection(self.db_path)) as conn:
            if not query_text:
                users = db.fetch_all_users(conn, include_admins=is_admin)
            elif "@" in query_text:
                users = db.fetch_user(conn, email=query_text)
            else:
                users = db.fetch_user(conn, surName=query_text)

        self.users_table.setVisible(bool(users))
        self.users_empty.setVisible(not users)
        self.users_table.setRowCount(len(users))
        for row_idx, u in enumerate(users):
            self.users_table.setRowHeight(row_idx, 39)
            self.users_table.setItem(row_idx, 0, self._make_table_item(str(u["id"]), align_right=True))
            self.users_table.setItem(row_idx, 1, self._make_table_item(str(u["foreName"]), bold=True))
            self.users_table.setItem(row_idx, 2, self._make_table_item(str(u["surName"]), bold=True))
            self.users_table.setItem(row_idx, 3, self._make_table_item(str(u["age"]), align_right=True))
            self.users_table.setItem(row_idx, 4, self._make_table_item(str(u["email"])))
            role = "Admin" if u["is_admin"] else "Ordinary user"
            self.users_table.setItem(row_idx, 5, self._make_table_item(role))

    def refresh_profile_card(self):
        user = self._current_user()
        if user is None:
            self.active_user_label.clear()
            self.profile_name.clear()
            self.profile_initials.clear()
            self.profile_role.clear()
            for field in self.profile_fields.values():
                field.clear()
            return

        first, last = user["foreName"], user["surName"]
        name = f"{first} {last}"
        self.active_user_label.setText(name)
        self.profile_name.setText(name)
        self.profile_initials.setText(f"{first[:1]}{last[:1]}".upper())
        self.profile_role.setText("Admin" if user["is_admin"] else "Ordinary user")
        for key, field in self.profile_fields.items():
            field.setText(str(user[key]))

    def _ensure_user_selected(self) -> bool:
        if self.current_user_id is None:
            QMessageBox.warning(
                self,
                "No Active User",
                "Please register or select a user first.",
            )
            return False
        return True

    def _selected_purchase_id(self) -> int | None:
        row = self.purchases_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select Purchase", "Select a purchase row first.")
            return None
        return int(self.purchases_table.item(row, 0).text())

    def _selected_user_id(self) -> int | None:
        row = self.users_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select User", "Select a user row first.")
            return None
        return int(self.users_table.item(row, 0).text())

    def _update_purchase_total(self):
        try:
            unit_cents = db.parse_amount_to_cents(self.p_amount.text())
        except db.ValidationError:
            self.purchase_total.setText("Purchase total: —")
            return
        self.purchase_total.setText(f"Purchase total: {format_euros(unit_cents * self.p_qty.value())}")

    def _handle_add_purchase(self):
        if not self._ensure_user_selected():
            return
        try:
            qty = db_val.validate_quantity(self.p_qty.value())
            loc_raw = self.p_loc.text().strip()
            loc = db_val.validate_purchase_location(loc_raw) if loc_raw else None
            date_raw = self.p_date.text().strip() or None

            with closing(db.get_connection(self.db_path)) as conn:
                st.add_purchase(
                    conn,
                    user_id=self.current_user_id,
                    item=self.p_item.text(),
                    store=loc or "Unspecified",
                    price=self.p_amount.text(),
                    quantity=qty,
                    purchase_date=date.fromisoformat(
                        db_val.validate_date(date_raw)
                    ),
                )
            self.p_item.clear()
            self.p_amount.clear()
            self.p_date.clear()
            self.p_loc.clear()
            self.p_qty.setValue(1)
            self.refresh_workspace()
        except (db.ValidationError, ValueError) as exc:
            QMessageBox.warning(self, "Input Error", str(exc))

    def _handle_edit_purchase(self):
        if not self._ensure_user_selected():
            return
        pid = self._selected_purchase_id()
        if pid is None:
            return

        with closing(db.get_connection(self.db_path)) as conn:
            all_p = db.fetch_purchases(conn, self.current_user_id)
        target = next((p for p in all_p if p["id"] == pid), None)
        if not target:
            return

        dlg = EditPurchaseDialog(target, self)
        if dlg.exec() == QDialog.Accepted:
            try:
                with closing(db.get_connection(self.db_path)) as conn:
                    st.edit_purchase(conn, self.current_user_id, pid, **dlg.get_changes())
                self.refresh_workspace()
            except (db.ValidationError, ValueError) as exc:
                QMessageBox.warning(self, "Update Error", str(exc))

    def _handle_delete_purchase(self):
        if not self._ensure_user_selected():
            return
        pid = self._selected_purchase_id()
        if pid is None:
            return

        confirm = QMessageBox.question(
            self,
            "Delete Purchase",
            f"Delete purchase #{pid}?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            with closing(db.get_connection(self.db_path)) as conn:
                st.delete_purchase(conn, self.current_user_id, pid)
            self.refresh_workspace()

    def _handle_register_user(self):
        if not self._is_admin():
            return
        try:
            with closing(db.get_connection(self.db_path)) as conn:
                db.register_user(
                    conn,
                    self.u_fore.text(),
                    self.u_sur.text(),
                    self.u_age.text(),
                    self.u_email.text(),
                    self.u_password.text(),
                    is_admin=self.u_role.currentData(),
                )
            self.u_fore.clear()
            self.u_sur.clear()
            self.u_age.clear()
            self.u_email.clear()
            self.u_password.clear()
            self.u_role.setCurrentIndex(0)
            self.refresh_workspace()
        except (db.ValidationError, db.DuplicateError, ValueError) as exc:
            QMessageBox.warning(self, "Registration Error", str(exc))

    def _edit_user_by_id(self, uid: int):
        if uid != self.current_user_id and not self._is_admin():
            return
        with closing(db.get_connection(self.db_path)) as conn:
            user = db.get_user(conn, uid)
        if not user:
            return

        dlg = EditUserDialog(user, self)
        if dlg.exec() == QDialog.Accepted:
            try:
                with closing(db.get_connection(self.db_path)) as conn:
                    db.update_user(conn, uid, **dlg.get_changes())
                self.refresh_workspace()
            except (db.ValidationError, db.DuplicateError, ValueError) as exc:
                QMessageBox.warning(self, "Update Error", str(exc))

    def _handle_edit_user(self):
        if not self._is_admin():
            return
        uid = self._selected_user_id()
        if uid is not None:
            self._edit_user_by_id(uid)

    def _handle_edit_active_user(self):
        if not self._ensure_user_selected():
            return
        self._edit_user_by_id(self.current_user_id)

    def _handle_delete_user(self):
        if not self._is_admin():
            return
        uid = self._selected_user_id()
        if uid is None:
            return

        confirm = QMessageBox.question(
            self,
            "Delete User",
            f"Delete user #{uid} and all of their purchases?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                with closing(db.get_connection(self.db_path)) as conn:
                    db.delete_user(conn, uid)
            except db.ValidationError as exc:
                QMessageBox.warning(self, "Delete Error", str(exc))
                return
            self.refresh_workspace()
