"""Welcome screen for Miserly."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class SpendingIllustration(QWidget):
    """Draw the welcome artwork at the size of its panel."""

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        scale = min(self.width() / 320, self.height() / 230)
        painter.translate((self.width() - 320 * scale) / 2, (self.height() - 230 * scale) / 2)
        painter.scale(scale, scale)

        painter.setPen(QPen(QColor("#608975"), 1))
        painter.setBrush(Qt.NoBrush)
        for radius in (69, 92, 113):
            painter.drawEllipse(QRectF(160 - radius, 115 - radius, 2 * radius, 2 * radius))

        painter.setPen(QPen(QColor("#8bac99"), 1))
        painter.setBrush(QColor("#315b4a"))
        painter.drawRoundedRect(QRectF(42, 48, 204, 139), 16, 16)

        painter.setPen(QPen(QColor("#608975"), 1))
        for y in (90, 119, 148, 166):
            painter.drawLine(65, y, 222, y)

        painter.setPen(Qt.NoPen)
        for x, height, color in ((72, 30, "#699b81"), (110, 56, "#8eb799"),
                                 (148, 43, "#8eb799"), (186, 80, "#dbeaa5")):
            painter.setBrush(QColor(color))
            painter.drawRoundedRect(QRectF(x, 166 - height, 23, height), 4, 4)

        painter.setBrush(QColor("#dbeaa5"))
        painter.drawEllipse(QRectF(224, 135, 62, 62))
        painter.setPen(QColor("#254f3d"))
        painter.setFont(QFont("serif", 24))
        painter.drawText(QRectF(224, 135, 62, 62), Qt.AlignCenter, "€")


class LandingPage(QWidget):
    def __init__(self, on_register_click, on_login_click, parent=None, *, compact=False):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        margin = 14 if compact else 32
        layout.setContentsMargins(margin, 18, margin, 22)
        layout.setSpacing(18)

        brand = QLabel("Miserly")
        brand.setObjectName("brand")
        layout.addWidget(brand)

        hero = QFrame()
        hero.setObjectName("heroCard")
        hero.setMinimumHeight(0 if compact else 340)
        hero_layout = QVBoxLayout(hero) if compact else QHBoxLayout(hero)
        hero_layout.setContentsMargins(20 if compact else 36, 24, 20, 24)

        title = QLabel("See where your\nmoney goes")
        title.setObjectName("heroTitle")
        if compact:
            title.setStyleSheet("font-size: 34px;")
            title.setWordWrap(True)
        subtitle = QLabel("Log purchases in euros and see how your spending adds up each month.")
        subtitle.setObjectName("heroSubtitle")
        subtitle.setWordWrap(True)

        buttons = QHBoxLayout()
        register = QPushButton("Create Account")
        register.setObjectName("primaryBtn")
        register.clicked.connect(on_register_click)
        login = QPushButton("Log In")
        login.setObjectName("ghostBtn")
        login.clicked.connect(on_login_click)
        buttons.addWidget(register)
        buttons.addWidget(login)
        buttons.addStretch()

        copy = QVBoxLayout()
        copy.setSpacing(12)
        copy.addStretch()
        copy.addWidget(title)
        copy.addWidget(subtitle)
        copy.addSpacing(6)
        copy.addLayout(buttons)
        copy.addStretch()
        hero_layout.addLayout(copy, 5)
        illustration = SpendingIllustration()
        if compact:
            illustration.setMinimumHeight(160)
        hero_layout.addWidget(illustration, 4)
        layout.addWidget(hero, 1)

        cards = QVBoxLayout() if compact else QHBoxLayout()
        cards.setSpacing(12)
        for heading, description in (
            ("Expenses", "Keep a record of what you bought, when, and where."),
            ("Monthly Totals", "See which months cost the most at a glance."),
            ("Your Profile", "Use your own account to keep your spending separate."),
        ):
            card = QFrame()
            card.setObjectName("surfaceCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 18, 18, 18)
            title = QLabel(heading)
            title.setObjectName("cardHeading")
            detail = QLabel(description)
            detail.setObjectName("mutedText")
            detail.setWordWrap(True)
            card_layout.addWidget(title)
            card_layout.addWidget(detail)
            card_layout.addStretch()
            cards.addWidget(card, 1)
        layout.addLayout(cards)
