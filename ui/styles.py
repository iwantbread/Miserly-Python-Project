"""Centralized stylesheet and formatting helpers for Miserly UI."""


def format_euros(cents: int | None) -> str:
    """Format an integer cent value as a Euro currency string."""
    value = (cents or 0) / 100
    return f"€{value:,.2f}"


APP_STYLESHEET = """
/* Base defaults: enforce high-contrast dark text on light surfaces */
QMainWindow, QDialog, QWidget {
    background-color: #f1f5f9;
    color: #0f172a;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}

QLabel {
    background-color: transparent;
    color: #0f172a;
}

/* Landing Hero Card */
QFrame#heroCard {
    background: qlineargradient(
        x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #0f172a,
        stop: 0.55 #1e293b,
        stop: 1 #1d4ed8
    );
    border-radius: 16px;
    border: 1px solid #1e3a8a;
}

QLabel#badgeLabel {
    color: #93c5fd;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.2px;
}

QLabel#heroTitle {
    color: #ffffff;
    font-size: 30px;
    font-weight: 800;
}

QLabel#heroSubtitle {
    color: #cbd5e1;
    font-size: 14px;
    line-height: 1.4;
}

/* Surface Cards & KPI Cards */
QFrame#surfaceCard, QFrame#kpiCard {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

QFrame#kpiAccentCard {
    background-color: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 12px;
}

QLabel#cardHeading {
    color: #0f172a;
    font-size: 15px;
    font-weight: 700;
}

QLabel#mutedText {
    color: #475569;
    font-size: 12px;
}

QLabel#kpiLabel {
    color: #64748b;
    font-size: 12px;
    font-weight: 600;
}

QLabel#kpiValue {
    color: #0f172a;
    font-size: 22px;
    font-weight: 800;
}

QLabel#kpiAccentValue {
    color: #1d4ed8;
    font-size: 22px;
    font-weight: 800;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    background-color: #ffffff;
    top: -1px;
}

QTabBar::tab {
    background-color: #e2e8f0;
    color: #334155;
    padding: 9px 20px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 600;
}

QTabBar::tab:hover {
    background-color: #cbd5e1;
    color: #0f172a;
}

QTabBar::tab:selected {
    background-color: #ffffff;
    color: #1d4ed8;
    border: 1px solid #cbd5e1;
    border-bottom-color: #ffffff;
}

/* Buttons */
QPushButton#primaryBtn {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
}

QPushButton#primaryBtn:hover {
    background-color: #1d4ed8;
}

QPushButton#primaryBtn:pressed {
    background-color: #1e40af;
}

QPushButton#secondaryBtn {
    background-color: #e2e8f0;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
}

QPushButton#secondaryBtn:hover {
    background-color: #cbd5e1;
}

QPushButton#ghostBtn {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 7px 14px;
    font-weight: 600;
}

QPushButton#ghostBtn:hover {
    background-color: #f8fafc;
    border-color: #94a3b8;
}

QFrame#heroCard QPushButton#ghostBtn {
    background-color: rgba(255, 255, 255, 0.10);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.35);
}

QFrame#heroCard QPushButton#ghostBtn:hover {
    background-color: rgba(255, 255, 255, 0.20);
}

QPushButton#dangerBtn {
    background-color: #dc2626;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
}

QPushButton#dangerBtn:hover {
    background-color: #b91c1c;
}

/* Inputs */
QLineEdit, QComboBox, QSpinBox {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 7px 10px;
    background-color: #ffffff;
    color: #0f172a;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1.5px solid #2563eb;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #0f172a;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
    border: 1px solid #cbd5e1;
}

/* Tables: explicit dark foreground and clean light headers */
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f8fafc;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    gridline-color: #e2e8f0;
    selection-background-color: #dbeafe;
    selection-color: #0f172a;
}

QTableWidget::item {
    color: #0f172a;
    padding: 6px 8px;
}

QTableWidget::item:selected {
    background-color: #dbeafe;
    color: #0f172a;
}

QHeaderView::section {
    background-color: #f1f5f9;
    color: #334155;
    font-weight: 700;
    padding: 7px 8px;
    border: none;
    border-bottom: 1px solid #cbd5e1;
    border-right: 1px solid #e2e8f0;
}

QTableCornerButton::section {
    background-color: #f1f5f9;
    border: none;
    border-bottom: 1px solid #cbd5e1;
    border-right: 1px solid #e2e8f0;
}

/* Progress Bars for Monthly Breakdown */
QProgressBar {
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    background-color: #f1f5f9;
    text-align: center;
    color: #0f172a;
    font-weight: 600;
    height: 18px;
}

QProgressBar::chunk {
    background-color: #2563eb;
    border-radius: 5px;
}
"""