"""Shared colors, typography, and currency formatting for Miserly."""


def format_euros(cents: int | None) -> str:
    """Format an integer cent value as a Euro currency string."""
    value = (cents or 0) / 100
    return f"€{value:,.2f}"


APP_STYLESHEET = """
QWidget {
    color: #23382e;
    font-size: 13px;
}

QMainWindow, QDialog, QMessageBox {
    background-color: #f5f4ed;
}

QLabel {
    background-color: transparent;
}

QFrame#heroCard, QFrame#identityCard {
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #152c25, stop: 1 #245747);
    border-radius: 22px;
}

QFrame#surfaceCard, QFrame#kpiCard {
    background-color: #fffefa;
    border: 1px solid #dedfd3;
    border-radius: 14px;
}

QFrame#kpiAccentCard, QFrame#loginCard {
    background-color: #e7efdf;
    border: 1px solid #d5e0cb;
    border-radius: 14px;
}

QLabel#brand {
    color: #1d4534;
    font-size: 23px;
    font-weight: 800;
}

QLabel#heroTitle {
    color: #fffefa;
    font-family: Georgia, "DejaVu Serif", serif;
    font-size: 48px;
}

QLabel#heroSubtitle {
    color: #d7e8d9;
    font-size: 15px;
}

QLabel#profileName {
    color: #fffefa;
    font-family: Georgia, "DejaVu Serif", serif;
    font-size: 31px;
}

QLabel#profileRole {
    color: #d7e8d9;
}

QLabel#avatar {
    background-color: #dbeaa5;
    color: #19392d;
    border-radius: 30px;
    font-size: 22px;
    font-weight: 700;
}

QLabel#pageHeading {
    font-family: Georgia, "DejaVu Serif", serif;
    font-size: 27px;
}

QLabel#cardHeading {
    font-size: 16px;
    font-weight: 700;
}

QLabel#mutedText, QLabel#kpiLabel {
    color: #526458;
}

QLabel#kpiValue, QLabel#kpiAccentValue {
    color: #183e31;
    font-size: 26px;
    font-weight: 700;
}

QLabel#accountLabel {
    background-color: #e7efdf;
    color: #224b37;
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
}

QTabWidget::pane {
    background-color: #faf9f3;
    border: 1px solid #dedfd3;
    border-radius: 14px;
}

QTabBar::tab {
    background-color: #eeeee4;
    color: #475b50;
    padding: 10px 19px;
    margin-right: 5px;
    margin-bottom: 7px;
    border-radius: 8px;
    font-weight: 600;
}

QTabBar::tab:hover {
    background-color: #e1eadb;
}

QTabBar::tab:selected {
    background-color: #244c3c;
    color: #fffefa;
}

QPushButton {
    background-color: #fffefa;
    color: #263d32;
    border: 1px solid #d7dccf;
    border-radius: 8px;
    padding: 8px 13px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #e5ecdf;
    border-color: #b7c8b7;
}

QPushButton:focus {
    border: 1px solid #4f8468;
}

QPushButton#ghostBtn {
    background-color: #ffffff;
}

QPushButton#ghostBtn:hover {
    background-color: #e5ecdf;
}

QPushButton#primaryBtn {
    background-color: #285741;
    border-color: #285741;
    color: #ffffff;
}

QPushButton#primaryBtn:hover {
    background-color: #1c4634;
}

QPushButton#primaryBtn:focus {
    border-color: #bcd78d;
}

QPushButton#secondaryBtn {
    background-color: #edf1e8;
}

QPushButton#secondaryBtn:hover {
    background-color: #e5ecdf;
}

QFrame#heroCard QPushButton#primaryBtn {
    background-color: #dbeaa5;
    border-color: #dbeaa5;
    color: #1b392d;
}

QFrame#heroCard QPushButton#primaryBtn:hover {
    background-color: #edf5c8;
}

QFrame#heroCard QPushButton#ghostBtn {
    background-color: transparent;
    border-color: #8bac9b;
    color: #fffefa;
}

QFrame#heroCard QPushButton#ghostBtn:hover {
    background-color: #386451;
}

QPushButton#dangerBtn {
    background-color: #a63d35;
    border-color: #a63d35;
    color: #ffffff;
}

QPushButton#dangerBtn:hover {
    background-color: #862e29;
}

QLineEdit, QComboBox, QSpinBox {
    background-color: #fffefa;
    color: #23382e;
    placeholder-text-color: #65756a;
    border: 1px solid #cdd6c9;
    border-radius: 7px;
    padding: 7px 8px;
    selection-background-color: #285741;
    selection-color: #ffffff;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border-color: #427955;
}

QComboBox QAbstractItemView {
    background-color: #fffefa;
    selection-background-color: #dfeada;
    selection-color: #23382e;
}

QLabel#emptyState {
    background-color: #fffefa;
    color: #526458;
    border: 1px solid #dedfd3;
    border-radius: 9px;
    padding: 18px;
}

QTableWidget {
    background-color: #fffefa;
    alternate-background-color: #f4f6ed;
    border: 1px solid #dedfd3;
    border-radius: 9px;
    selection-background-color: #deebd8;
    selection-color: #23382e;
}

QTableWidget::item {
    padding: 4px 8px;
}

QHeaderView::section {
    background-color: #e9eee2;
    color: #344d3f;
    font-weight: 700;
    padding: 9px 8px;
    border: none;
    border-bottom: 1px solid #d9e1d3;
}

QProgressBar {
    background-color: #e8eee1;
    border: none;
    border-radius: 5px;
}

QProgressBar::chunk {
    background-color: #679b75;
    border-radius: 5px;
}
"""
