"""Multi-tab workspace screen (Expenses, Monthly Totals, Users, My Profile)."""

from contextlib import closing

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont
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
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import DatabaseModule as db
from DatabaseModule import validation as db_val

from .dialogs import EditPurchaseDialog, EditUserDialog
from .styles import format_euros


class WorkspacePage(QWidget):
    """Main operational workspace with 4 functional tabs."""

    def __init__(self, db_path: str, on_navigate, on_data_changed, parent=None):
        super().__init__(parent)
        self.db_path = db_path
        self.on_navigate = on_navigate
        self.on_data_changed = on_data_changed
        self.current_user_id: int | None = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(14)

        # Navigation header
        top_bar = QHBoxLayout()
        btn_home = QPushButton("Welcome")
        btn_home.setObjectName("ghostBtn")
        btn_home.clicked.connect(lambda: self.on_navigate("landing"))

        btn_auth = QPushButton("Register / Switch Account")
        btn_auth.setObjectName("ghostBtn")
        btn_auth.clicked.connect(lambda: self.on_navigate("auth"))

        brand = QLabel("Miserly")
        brand.setFont(QFont("Segoe UI", 18, QFont.Bold))

        top_bar.addWidget(btn_home)
        top_bar.addWidget(btn_auth)
        top_bar.addSpacing(10)
        top_bar.addWidget(brand)
        top_bar.addStretch()

        top_bar.addWidget(QLabel("Active User:"))
        self.user_combo = QComboBox()
        self.user_combo.setMinimumWidth(270)
        self.user_combo.currentIndexChanged.connect(self._on_user_changed)
        top_bar.addWidget(self.user_combo)

        btn_reload = QPushButton("Refresh")
        btn_reload.setObjectName("secondaryBtn")
        btn_reload.clicked.connect(self.on_data_changed)
        top_bar.addWidget(btn_reload)

        layout.addLayout(top_bar)

        # Tabs
        self.tabs = QTabWidget()
        self.tab_expenses = QWidget()
        self.tab_monthly = QWidget()
        self.tab_users = QWidget()
        self.tab_profile = QWidget()

        self.tabs.addTab(self.tab_expenses, "Expenses")
        self.tabs.addTab(self.tab_monthly, "Monthly Totals")
        self.tabs.addTab(self.tab_users, "Users")
        self.tabs.addTab(self.tab_profile, "My Profile")

        self._build_expenses_tab()
        self._build_monthly_tab()
        self._build_users_tab()
        self._build_profile_tab()

        layout.addWidget(self.tabs)

    def _build_expenses_tab(self):
        layout = QVBoxLayout(self.tab_expenses)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        # KPI cards
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.kpi_total_val, card_total = self._make_kpi_card("Total Spent", accent=True)
        self.kpi_count_val, card_count = self._make_kpi_card("Purchases Count")
        self.kpi_avg_val, card_avg = self._make_kpi_card("Average Entry")
        kpi_row.addWidget(card_total)
        kpi_row.addWidget(card_count)
        kpi_row.addWidget(card_avg)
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
        self.p_amount.setPlaceholderText("Amount in €, e.g. 12.50")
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

        form_grid.addWidget(QLabel("Item:"), 0, 0)
        form_grid.addWidget(self.p_item, 0, 1)
        form_grid.addWidget(QLabel("Amount (€):"), 0, 2)
        form_grid.addWidget(self.p_amount, 0, 3)
        form_grid.addWidget(QLabel("Qty:"), 0, 4)
        form_grid.addWidget(self.p_qty, 0, 5)

        form_grid.addWidget(QLabel("Date:"), 1, 0)
        form_grid.addWidget(self.p_date, 1, 1)
        form_grid.addWidget(QLabel("Location:"), 1, 2)
        form_grid.addWidget(self.p_loc, 1, 3)
        form_grid.addWidget(btn_add, 1, 4, 1, 2)

        layout.addWidget(form_card)

        # Purchases table
        self.purchases_table = QTableWidget(0, 6)
        self.purchases_table.setHorizontalHeaderLabels(
            ["ID", "Date", "Item", "Location", "Qty", "Amount"]
        )
        self.purchases_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.purchases_table.verticalHeader().setVisible(False)
        self.purchases_table.setAlternatingRowColors(True)
        self.purchases_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.purchases_table.setSelectionMode(QTableWidget.SingleSelection)
        self.purchases_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.purchases_table)

        # Table row actions
        actions = QHBoxLayout()
        btn_edit = QPushButton("Edit Selected")
        btn_edit.setObjectName("secondaryBtn")
        btn_edit.clicked.connect(self._handle_edit_purchase)

        btn_del = QPushButton("Delete Selected")
        btn_del.setObjectName("dangerBtn")
        btn_del.clicked.connect(self._handle_delete_purchase)

        actions.addStretch()
        actions.addWidget(btn_edit)
        actions.addWidget(btn_del)
        layout.addLayout(actions)

    def _build_monthly_tab(self):
        layout = QVBoxLayout(self.tab_monthly)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        info = QLabel("Monthly spending totals calculated by monthly_totals() for the active user.")
        info.setObjectName("mutedText")
        layout.addWidget(info)

        self.monthly_table = QTableWidget(0, 3)
        self.monthly_table.setHorizontalHeaderLabels(["Month", "Total Spent", "Share of Peak Month"])
        self.monthly_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.monthly_table.verticalHeader().setVisible(False)
        self.monthly_table.setAlternatingRowColors(True)
        self.monthly_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.monthly_table)

    def _build_users_tab(self):
        layout = QVBoxLayout(self.tab_users)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        reg_layout = QHBoxLayout()
        self.u_fore = QLineEdit()
        self.u_fore.setPlaceholderText("First name")
        self.u_sur = QLineEdit()
        self.u_sur.setPlaceholderText("Surname")
        self.u_age = QLineEdit()
        self.u_age.setPlaceholderText("Age")
        self.u_age.setMaximumWidth(80)
        self.u_email = QLineEdit()
        self.u_email.setPlaceholderText("name@example.com")

        btn_reg = QPushButton("+ Register User")
        btn_reg.setObjectName("primaryBtn")
        btn_reg.clicked.connect(self._handle_register_user)

        reg_layout.addWidget(self.u_fore)
        reg_layout.addWidget(self.u_sur)
        reg_layout.addWidget(self.u_age)
        reg_layout.addWidget(self.u_email)
        reg_layout.addWidget(btn_reg)
        layout.addLayout(reg_layout)

        search_layout = QHBoxLayout()
        self.u_search = QLineEdit()
        self.u_search.setPlaceholderText("Search by email or surname (blank = show all users)")
        btn_search = QPushButton("Search")
        btn_search.setObjectName("secondaryBtn")
        btn_search.clicked.connect(self.refresh_users_table)
        search_layout.addWidget(self.u_search)
        search_layout.addWidget(btn_search)
        layout.addLayout(search_layout)

        self.users_table = QTableWidget(0, 5)
        self.users_table.setHorizontalHeaderLabels(["ID", "First Name", "Surname", "Age", "Email"])
        self.users_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.users_table.setSelectionMode(QTableWidget.SingleSelection)
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.users_table)

        u_actions = QHBoxLayout()
        btn_u_edit = QPushButton("Edit User")
        btn_u_edit.setObjectName("secondaryBtn")
        btn_u_edit.clicked.connect(self._handle_edit_user)

        btn_u_del = QPushButton("Delete User")
        btn_u_del.setObjectName("dangerBtn")
        btn_u_del.clicked.connect(self._handle_delete_user)

        u_actions.addStretch()
        u_actions.addWidget(btn_u_edit)
        u_actions.addWidget(btn_u_del)
        layout.addLayout(u_actions)

    def _build_profile_tab(self):
        layout = QVBoxLayout(self.tab_profile)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        card = QFrame()
        card.setObjectName("surfaceCard")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(24, 22, 24, 22)
        card_lay.setSpacing(12)

        lbl_title = QLabel("Active User Profile")
        lbl_title.setObjectName("cardHeading")

        self.profile_info = QLabel("No user selected.")
        self.profile_info.setStyleSheet("color: #1e293b; font-size: 14px;")

        btn_row = QHBoxLayout()
        btn_edit_me = QPushButton("Edit Active Profile")
        btn_edit_me.setObjectName("primaryBtn")
        btn_edit_me.clicked.connect(self._handle_edit_active_user)

        btn_open_auth = QPushButton("Open Registration / Switch Screen")
        btn_open_auth.setObjectName("secondaryBtn")
        btn_open_auth.clicked.connect(lambda: self.on_navigate("auth"))

        btn_row.addWidget(btn_edit_me)
        btn_row.addWidget(btn_open_auth)
        btn_row.addStretch()

        card_lay.addWidget(lbl_title)
        card_lay.addWidget(self.profile_info)
        card_lay.addSpacing(8)
        card_lay.addLayout(btn_row)

        layout.addWidget(card)
        layout.addStretch()

    def _make_kpi_card(self, label_text: str, accent: bool = False) -> tuple[QLabel, QFrame]:
        card = QFrame()
        card.setObjectName("kpiAccentCard" if accent else "kpiCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setObjectName("kpiLabel")

        val = QLabel("—")
        val.setObjectName("kpiAccentValue" if accent else "kpiValue")

        lay.addWidget(lbl)
        lay.addWidget(val)
        return val, card

    def _make_table_item(self, text: str, align_right: bool = False, bold: bool = False) -> QTableWidgetItem:
        """Create a table cell with explicit dark text brush so OS themes never hide text."""
        item = QTableWidgetItem(text)
        item.setForeground(QBrush(QColor("#0f172a")))
        if bold:
            font = item.font()
            font.setBold(True)
            item.setFont(font)
        if align_right:
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        else:
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        return item

    def refresh_workspace(self):
        """Reload dropdown, tables, and active user profile card."""
        self._refresh_user_combo()
        self.refresh_users_table()
        self.refresh_purchases_and_monthly()
        self.refresh_profile_card()

    def _refresh_user_combo(self):
        prev_id = self.current_user_id
        self.user_combo.blockSignals(True)
        self.user_combo.clear()

        with closing(db.get_connection(self.db_path)) as conn:
            all_users = db.fetch_all_users(conn)

        selected_idx = -1
        for idx, u in enumerate(all_users):
            label = f"#{u['id']} — {u['foreName']} {u['surName']} ({u['email']})"
            self.user_combo.addItem(label, userData=u["id"])
            if u["id"] == prev_id:
                selected_idx = idx

        if all_users:
            self.user_combo.setCurrentIndex(selected_idx if selected_idx >= 0 else 0)
            self.current_user_id = self.user_combo.currentData()
        else:
            self.current_user_id = None

        self.user_combo.blockSignals(False)

    def _on_user_changed(self):
        self.current_user_id = self.user_combo.currentData()
        self.refresh_purchases_and_monthly()
        self.refresh_profile_card()

    def refresh_purchases_and_monthly(self):
        self.purchases_table.setRowCount(0)
        self.monthly_table.setRowCount(0)

        if self.current_user_id is None:
            self.kpi_total_val.setText("€0.00")
            self.kpi_count_val.setText("0")
            self.kpi_avg_val.setText("€0.00")
            return

        with closing(db.get_connection(self.db_path)) as conn:
            purchases = db.fetch_purchases(conn, self.current_user_id)
            totals = db.monthly_totals(conn, self.current_user_id)

        total_cents = sum(int(p["amount_cents"]) for p in purchases)
        count = len(purchases)
        avg_cents = round(total_cents / count) if count else 0

        self.kpi_total_val.setText(format_euros(total_cents))
        self.kpi_count_val.setText(str(count))
        self.kpi_avg_val.setText(format_euros(avg_cents))

        self.purchases_table.setRowCount(count)
        for row_idx, p in enumerate(purchases):
            self.purchases_table.setRowHeight(row_idx, 34)
            self.purchases_table.setItem(row_idx, 0, self._make_table_item(str(p["id"]), align_right=True))
            self.purchases_table.setItem(row_idx, 1, self._make_table_item(str(p["purchased_on"])))
            self.purchases_table.setItem(row_idx, 2, self._make_table_item(str(p["item"]), bold=True))
            self.purchases_table.setItem(
                row_idx, 3, self._make_table_item(str(p.get("purchase_location") or "—"))
            )
            self.purchases_table.setItem(
                row_idx, 4, self._make_table_item(str(p.get("quantity") or 1), align_right=True)
            )
            self.purchases_table.setItem(
                row_idx, 5, self._make_table_item(format_euros(p["amount_cents"]), align_right=True, bold=True)
            )

        max_cents = max((int(m["total_cents"] or 0) for m in totals), default=1) or 1
        self.monthly_table.setRowCount(len(totals))
        for row_idx, m in enumerate(totals):
            self.monthly_table.setRowHeight(row_idx, 36)
            m_cents = int(m["total_cents"] or 0)
            pct = round((m_cents / max_cents) * 100)

            self.monthly_table.setItem(row_idx, 0, self._make_table_item(str(m["month"]), bold=True))
            self.monthly_table.setItem(
                row_idx, 1, self._make_table_item(format_euros(m_cents), align_right=True, bold=True)
            )

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(pct)
            bar.setFormat(f"{pct}%")
            self.monthly_table.setCellWidget(row_idx, 2, bar)

    def refresh_users_table(self):
        query_text = self.u_search.text().strip()
        with closing(db.get_connection(self.db_path)) as conn:
            if not query_text:
                users = db.fetch_all_users(conn)
            elif "@" in query_text:
                users = db.fetch_user(conn, email=query_text)
            else:
                users = db.fetch_user(conn, surName=query_text)

        self.users_table.setRowCount(len(users))
        for row_idx, u in enumerate(users):
            self.users_table.setRowHeight(row_idx, 34)
            self.users_table.setItem(row_idx, 0, self._make_table_item(str(u["id"]), align_right=True))
            self.users_table.setItem(row_idx, 1, self._make_table_item(str(u["foreName"]), bold=True))
            self.users_table.setItem(row_idx, 2, self._make_table_item(str(u["surName"]), bold=True))
            self.users_table.setItem(row_idx, 3, self._make_table_item(str(u["age"]), align_right=True))
            self.users_table.setItem(row_idx, 4, self._make_table_item(str(u["email"])))

    def refresh_profile_card(self):
        if self.current_user_id is None:
            self.profile_info.setText("No active user selected. Go to Registration / Switch Account.")
            return

        with closing(db.get_connection(self.db_path)) as conn:
            active_user = db.get_user(conn, self.current_user_id)

        if active_user:
            self.profile_info.setText(
                f"User ID: #{active_user['id']}\n"
                f"Full Name: {active_user['foreName']} {active_user['surName']}\n"
                f"Age: {active_user['age']}\n"
                f"Email: {active_user['email']}"
            )
        else:
            self.profile_info.setText("No active user selected.")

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

    def _handle_add_purchase(self):
        if not self._ensure_user_selected():
            return
        try:
            qty = db_val.validate_quantity(self.p_qty.value())
            loc_raw = self.p_loc.text().strip()
            loc = db_val.validate_purchase_location(loc_raw) if loc_raw else None
            date_raw = self.p_date.text().strip() or None

            with closing(db.get_connection(self.db_path)) as conn:
                db.add_purchase(
                    conn,
                    user_id=self.current_user_id,
                    item=self.p_item.text(),
                    amount=self.p_amount.text(),
                    quantity=qty,
                    purchased_on=date_raw,
                    purchase_location=loc,
                )
            self.p_item.clear()
            self.p_amount.clear()
            self.p_date.clear()
            self.p_loc.clear()
            self.p_qty.setValue(1)
            self.on_data_changed()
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
                    db.update_purchase(conn, self.current_user_id, pid, **dlg.get_changes())
                self.on_data_changed()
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
                db.delete_purchase(conn, self.current_user_id, pid)
            self.on_data_changed()

    def _handle_register_user(self):
        try:
            with closing(db.get_connection(self.db_path)) as conn:
                new_id = db.register_user(
                    conn,
                    self.u_fore.text(),
                    self.u_sur.text(),
                    self.u_age.text(),
                    self.u_email.text(),
                )
            self.u_fore.clear()
            self.u_sur.clear()
            self.u_age.clear()
            self.u_email.clear()
            self.current_user_id = new_id
            self.on_data_changed()
        except (db.ValidationError, db.DuplicateError, ValueError) as exc:
            QMessageBox.warning(self, "Registration Error", str(exc))

    def _edit_user_by_id(self, uid: int):
        with closing(db.get_connection(self.db_path)) as conn:
            user = db.get_user(conn, uid)
        if not user:
            return

        dlg = EditUserDialog(user, self)
        if dlg.exec() == QDialog.Accepted:
            try:
                with closing(db.get_connection(self.db_path)) as conn:
                    db.update_user(conn, uid, **dlg.get_changes())
                self.on_data_changed()
            except (db.ValidationError, db.DuplicateError, ValueError) as exc:
                QMessageBox.warning(self, "Update Error", str(exc))

    def _handle_edit_user(self):
        uid = self._selected_user_id()
        if uid is not None:
            self._edit_user_by_id(uid)

    def _handle_edit_active_user(self):
        if not self._ensure_user_selected():
            return
        self._edit_user_by_id(self.current_user_id)

    def _handle_delete_user(self):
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
            with closing(db.get_connection(self.db_path)) as conn:
                db.delete_user(conn, uid)
            if self.current_user_id == uid:
                self.current_user_id = None
            self.on_data_changed()