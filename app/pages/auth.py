"""Log in, sign up, and the interest picker used by sign up."""
from datetime import date

from PyQt5.QtCore import QDate
from InterestPage import Ui_Interest
from LogInPage import Ui_LogIn
from SignUpPage import Ui_SignUp

from app import dialogs
from app.components import ToggleGroup
from app.navigation import Page
from app.pages.base import BasePage
from shared.validation import (MIN_AGE, MIN_INTERESTS, is_valid_email, is_valid_social_link,
                               validate_password)


class LoginPage(BasePage):
    ui_class = Ui_LogIn

    def connect_signals(self):
        self.ui.LI_LogInPB.clicked.connect(self.log_in)
        self.ui.LI_PasswordLE.returnPressed.connect(self.log_in)
        self.link(self.ui.LI_SignUpPB, Page.SIGNUP)
        self.link(self.ui.LIbackButton, Page.HOME)

    def log_in(self):
        username = self.ui.LI_UsernameLE.text().strip()
        password = self.ui.LI_PasswordLE.text()
        if not username or not password:
            dialogs.error(self, "Please enter your username and password.")
            return

        user = self.call_api(self.api.auth.log_in, username, password)
        if user is None:
            return
        self.ui.LI_PasswordLE.clear()
        dialogs.info(self, f"Welcome back, {user['username']}!", "Login Success")
        self.main_window.log_in(user)

    def reset(self):
        self.ui.LI_UsernameLE.clear()
        self.ui.LI_PasswordLE.clear()


class SignUpPage(BasePage):
    ui_class = Ui_SignUp

    def __init__(self, main_window):
        self.interests = []
        super().__init__(main_window)

    @property
    def text_fields(self):
        ui = self.ui
        return [ui.SU_UsernameLE, ui.SU_PasswordLE, ui.SU_LocationLE, ui.SU_SocialLinkLE, ui.SU_EmailLE]

    def connect_signals(self):
        self.ui.SU_SignUpPB.clicked.connect(self.sign_up)
        self.ui.SU_LogInPB.clicked.connect(self.back_to_login)
        self.ui.SU_InterestPB.clicked.connect(self.pick_interests)
        self.ui.SU_TermsandPrivacyChB.clicked.connect(self.on_terms_clicked)

    # Navigation -------------------------------------------------------------

    def pick_interests(self):
        self.go_to(Page.INTERESTS, selected=self.interests, on_done=self.set_interests)

    def set_interests(self, interests):
        self.interests = list(interests)
        count = len(self.interests)
        self.ui.SU_InterestPB.setText(f"{count} Interests" if count else "Select Interests")

    def on_terms_clicked(self, checked):
        if checked:  # let them read what they are agreeing to
            self.go_to(Page.TERMS)

    def back_to_login(self):
        has_input = any(field.text() for field in self.text_fields) or self.interests
        if has_input and not dialogs.confirm(
                self, "Are you sure you want to stop the sign-up process?", "Continue Sign Up?"):
            return
        self.reset()
        self.go_to(Page.LOGIN)

    # Form -------------------------------------------------------------------

    def age(self):
        born = self.ui.SU_DOB.date().toPyDate()
        today = date.today()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))

    def form_data(self):
        ui = self.ui
        return {
            "username": ui.SU_UsernameLE.text().strip(),
            "password": ui.SU_PasswordLE.text(),
            "age": self.age(),
            "gender": ui.SU_GenderCB.currentText(),
            "location": ui.SU_LocationLE.text().strip(),
            "email": ui.SU_EmailLE.text().strip(),
            "social_link": ui.SU_SocialLinkLE.text().strip(),
            "interests": self.interests,
        }

    def form_error(self, data):
        """What is wrong with the form, or None. The server checks again."""
        if not (data["username"] and data["password"] and data["location"] and data["email"]):
            return "Please fill in all the required fields."
        password_issue = validate_password(data["password"])
        if password_issue:
            return password_issue
        if data["age"] < MIN_AGE:
            return f"You must be at least {MIN_AGE} years old. Please check your date of birth."
        if not is_valid_email(data["email"]):
            return "Please enter a valid email address."
        if data["social_link"] and not is_valid_social_link(data["social_link"]):
            return "Invalid social media link. Please enter a valid link."
        if len(data["interests"]) < MIN_INTERESTS:
            return f"Please select at least {MIN_INTERESTS} interests."
        if not self.ui.SU_TermsandPrivacyChB.isChecked():
            return "You must accept the Terms and Conditions to create an account."
        return None

    def sign_up(self):
        data = self.form_data()
        problem = self.form_error(data)
        if problem:
            dialogs.error(self, problem)
            return
        if self.call_api(self.api.users.sign_up, **data) is None:
            return
        dialogs.info(self, "Account created successfully! You can now log in.", "Success")
        self.reset()
        self.go_to(Page.LOGIN)

    def reset(self):
        for field in self.text_fields:
            field.clear()
        self.ui.SU_DOB.setDate(QDate.currentDate())
        self.ui.SU_GenderCB.setCurrentIndex(0)
        self.ui.SU_TermsandPrivacyChB.setChecked(False)
        self.set_interests([])


class InterestsPage(BasePage):
    ui_class = Ui_Interest

    def __init__(self, main_window):
        self.on_done = None
        super().__init__(main_window)

    def connect_signals(self):
        buttons = [getattr(self.ui, f"pushButton_{number}") for number in range(1, 16)]
        self.choices = ToggleGroup(buttons, on_change=self.show_count)
        self.ui.INTpushButton.clicked.connect(self.done)

    def on_enter(self, selected=(), on_done=None, **kwargs):
        self.on_done = on_done
        self.choices.set_selected(selected)

    def show_count(self, selected):
        self.ui.placeholderText.setText(f"{len(selected)} selected")

    def done(self):
        interests = self.choices.selected()
        if len(interests) < MIN_INTERESTS:
            dialogs.error(self, f"Please select at least {MIN_INTERESTS} interests.")
            return
        if self.on_done:
            self.on_done(interests)
        self.go_to(Page.SIGNUP)
