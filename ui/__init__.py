"""UI package for the Miserly PySide6 desktop application."""

from .auth_page import AuthAndOnboardingPage
from .dialogs import EditPurchaseDialog, EditUserDialog
from .landing_page import LandingPage
from .styles import APP_STYLESHEET, format_euros
from .workspace_page import WorkspacePage

__all__ = [
    "APP_STYLESHEET",
    "format_euros",
    "EditPurchaseDialog",
    "EditUserDialog",
    "LandingPage",
    "AuthAndOnboardingPage",
    "WorkspacePage",
]