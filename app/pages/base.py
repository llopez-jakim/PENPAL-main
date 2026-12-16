"""BasePage: what every page in the main window has in common."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QWidget

from app import dialogs
from app.api import ApiError


class BasePage(QWidget):
    """One screen of the app.

    Subclasses set ``ui_class`` to the Qt Designer class from FRONTEND/ that
    draws the screen, connect its buttons in ``connect_signals``, and may
    override ``on_enter`` (runs each time the page is shown) and ``reset``
    (runs on log out).
    """

    ui_class = None

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        # Lets the page's own stylesheet paint its background.
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.ui = self.ui_class()
        self.ui.setupUi(self)
        self.connect_signals()

    # Hooks for subclasses ---------------------------------------------------

    def connect_signals(self):
        pass

    def on_enter(self, **kwargs):
        pass

    def reset(self):
        pass

    # Shortcuts ---------------------------------------------------------------

    @property
    def api(self):
        return self.main_window.api

    @property
    def username(self):
        return self.main_window.username

    def go_to(self, page, **kwargs):
        self.main_window.go_to(page, **kwargs)

    def link(self, button, page):
        """Make a button open another page."""
        button.clicked.connect(lambda: self.go_to(page))

    def call_api(self, method, *args, **kwargs):
        """Call an API method (e.g. self.api.users.profile).

        Returns its result, or shows the error and returns None if it fails.
        """
        try:
            return method(*args, **kwargs)
        except ApiError as exc:
            dialogs.error(self, str(exc))
            return None
