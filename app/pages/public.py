"""Pages you can open without logging in."""
from AboutUsPage import Ui_AboutUs
from ContactUsPage import Ui_ContactUs
from HomePage import Ui_Homepage
from PrivacyPolicy import Ui_PrivacyPolicy
from TermsAndCondition import Ui_TermsAndCondition
from WelcomePage import Ui_WelcomePage

from app.navigation import Page
from app.pages.base import BasePage


class WelcomePage(BasePage):
    ui_class = Ui_WelcomePage

    def connect_signals(self):
        self.link(self.ui.press_to_continue, Page.HOME)


class HomePage(BasePage):
    ui_class = Ui_Homepage

    # Pages opened by the floating "+" menu, in the order of its buttons.
    QUICK_MENU = [Page.LOGIN, Page.SIGNUP, Page.ABOUT, Page.CONTACT, Page.PRIVACY]

    def connect_signals(self):
        self.link(self.ui.LogIn_2, Page.LOGIN)
        self.link(self.ui.SignUp, Page.SIGNUP)
        self.link(self.ui.AboutUs, Page.ABOUT)
        self.link(self.ui.about_us_button, Page.ABOUT)
        self.link(self.ui.contact_us_button, Page.CONTACT)
        self.link(self.ui.privacy_policy_button, Page.PRIVACY)
        for button, page in zip(self.ui.buttons, self.QUICK_MENU):
            self.link(button, page)


class AboutUsPage(BasePage):
    ui_class = Ui_AboutUs

    def connect_signals(self):
        self.link(self.ui.AUbackButton, Page.HOME)


class ContactUsPage(BasePage):
    ui_class = Ui_ContactUs

    def connect_signals(self):
        self.link(self.ui.CUbackButton, Page.HOME)


class PrivacyPolicyPage(BasePage):
    ui_class = Ui_PrivacyPolicy

    def connect_signals(self):
        self.link(self.ui.PP_BackPB, Page.HOME)


class TermsPage(BasePage):
    """Opened from the sign-up form, so Back returns there."""
    ui_class = Ui_TermsAndCondition

    def connect_signals(self):
        self.link(self.ui.TAC_BackPB, Page.SIGNUP)
