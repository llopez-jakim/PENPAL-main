"""NavBar: the Home / Menu / Profile / Log Out buttons that logged-in pages share."""
from app.navigation import Page


class NavBar:
    def __init__(self, main_window, home=None, menu=None, profile=None, logout=None):
        targets = {home: Page.MAIN, menu: Page.FRIENDS, profile: Page.ACCOUNT}
        for button, page in targets.items():
            if button is not None:
                button.clicked.connect(lambda _=False, page=page: main_window.go_to(page))
        if logout is not None:
            logout.clicked.connect(lambda: main_window.log_out())
