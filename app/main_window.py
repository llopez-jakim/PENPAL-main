"""MainWindow: the single window of the app.

Every page lives in a QStackedWidget, so moving between pages swaps what is
shown instead of closing one window and opening another.
"""
from PyQt5.QtWidgets import QMainWindow, QStackedWidget

from app import dialogs
from app.api import ApiError
from app.navigation import Page
from app.pages.account import AccountSettingsPage, ChangeAvatarPage
from app.pages.auth import InterestsPage, LoginPage, SignUpPage
from app.pages.friends import FriendMenuPage
from app.pages.main_page import MainPage
from app.pages.public import (AboutUsPage, ContactUsPage, HomePage, PrivacyPolicyPage,
                              TermsPage, WelcomePage)

PAGE_CLASSES = {
    Page.WELCOME: WelcomePage,
    Page.HOME: HomePage,
    Page.ABOUT: AboutUsPage,
    Page.CONTACT: ContactUsPage,
    Page.PRIVACY: PrivacyPolicyPage,
    Page.TERMS: TermsPage,
    Page.LOGIN: LoginPage,
    Page.SIGNUP: SignUpPage,
    Page.INTERESTS: InterestsPage,
    Page.MAIN: MainPage,
    Page.FRIENDS: FriendMenuPage,
    Page.ACCOUNT: AccountSettingsPage,
    Page.CHANGE_AVATAR: ChangeAvatarPage,
}

WINDOW_SIZE = (1440, 850)


class MainWindow(QMainWindow):
    def __init__(self, api):
        super().__init__()
        self.api = api
        self.user = None  # {'user_id': ..., 'username': ...} while logged in
        # api is an app.api.PenPalApi; pages reach it as self.api

        self.setWindowTitle("PenPal")
        self.setFixedSize(*WINDOW_SIZE)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.pages = {}
        for name, page_class in PAGE_CLASSES.items():
            page = page_class(self)
            self.pages[name] = page
            self.stack.addWidget(page)

        self.go_to(Page.WELCOME)

    @property
    def username(self):
        return self.user['username'] if self.user else None

    def go_to(self, name, **kwargs):
        page = self.pages[name]
        self.stack.setCurrentWidget(page)
        page.on_enter(**kwargs)

    def log_in(self, user):
        self.user = user
        self.go_to(Page.MAIN)

    def log_out(self, message="Logged out successfully."):
        try:
            self.api.auth.log_out()
        except ApiError:
            pass  # the user is logged out on this side either way
        self.user = None
        for page in self.pages.values():
            page.reset()
        self.go_to(Page.HOME)
        if message:
            dialogs.info(self, message)
