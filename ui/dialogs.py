"""Modal edit dialogs for purchases and user profiles."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
)


class EditPurchaseDialog(QDialog):
    """Modal dialog for editing fields supported by update_purchase()."""

    def __init__(self, purchase: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Edit Purchase #{purchase['id']}")
        self.setMinimumWidth(300)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel(self.windowTitle())
        title.setObjectName("pageHeading")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        self.item_input = QLineEdit(str(purchase["item"]))
        self.amount_input = QLineEdit(f"{purchase['amount_cents'] / 100:.2f}")
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 1_000_000)
        self.quantity_input.setValue(int(purchase.get("quantity") or 1))
        self.date_input = QLineEdit(str(purchase["purchased_on"]))

        form.addRow("Item:", self.item_input)
        form.addRow("Unit price (€):", self.amount_input)
        form.addRow("Quantity:", self.quantity_input)
        form.addRow("Date (YYYY-MM-DD):", self.date_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setObjectName("primaryBtn")
        buttons.button(QDialogButtonBox.Cancel).setObjectName("secondaryBtn")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_changes(self) -> dict:
        """Return updated field dictionary for update_purchase()."""
        return {
            "item": self.item_input.text(),
            "amount": self.amount_input.text(),
            "quantity": self.quantity_input.value(),
            "purchased_on": self.date_input.text(),
        }


class EditUserDialog(QDialog):
    """Modal dialog for editing user profile details via update_user()."""

    def __init__(self, user: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Edit User #{user['id']}")
        self.setMinimumWidth(300)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel(self.windowTitle())
        title.setObjectName("pageHeading")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        self.fore_input = QLineEdit(str(user["foreName"]))
        self.sur_input = QLineEdit(str(user["surName"]))
        self.age_input = QLineEdit(str(user["age"]))
        self.email_input = QLineEdit(str(user["email"]))

        form.addRow("First name:", self.fore_input)
        form.addRow("Surname:", self.sur_input)
        form.addRow("Age:", self.age_input)
        form.addRow("Email:", self.email_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setObjectName("primaryBtn")
        buttons.button(QDialogButtonBox.Cancel).setObjectName("secondaryBtn")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_changes(self) -> dict:
        """Return updated field dictionary for update_user()."""
        return {
            "foreName": self.fore_input.text(),
            "surName": self.sur_input.text(),
            "age": self.age_input.text(),
            "email": self.email_input.text(),
        }