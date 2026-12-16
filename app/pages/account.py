"""Account settings and the avatar picker."""
from PyQt5.QtGui import QPixmap
from AccountSettings import Ui_AccountSettings
from ChangeProfile import Ui_ChangeProfile

from app import dialogs
from app.components import AvatarPicker, ConfirmedInput, NavBar
from app.navigation import Page
from app.pages.base import BasePage
from app.paths import avatar_path
from shared.validation import AVATARS, is_valid_email, is_valid_social_link, validate_password


def check(is_valid, message):
    """Turn a True/False check into a validator that returns a message."""
    return lambda value: None if is_valid(value) else message


class AccountSettingsPage(BasePage):
    ui_class = Ui_AccountSettings

    def connect_signals(self):
        ui = self.ui
        NavBar(self.main_window, home=ui.AS_HomePB, menu=ui.AS_MenuPB, logout=ui.AS_LogOutPB)
        self.link(ui.AS_EditAvatarPB, Page.CHANGE_AVATAR)
        ui.AS_SaveChangesPB.clicked.connect(self.save_changes)
        ui.AS_DeleteAccPB.clicked.connect(self.delete_account)

        # API field name -> its new/confirm inputs
        self.inputs = {
            "password": ConfirmedInput("password", ui.AS_EnterNewPassLE, ui.AS_ConfirmNewPass,
                                       validate=validate_password, secret=True),
            "email": ConfirmedInput("email", ui.AS_EnterNewEmLE, ui.AS_ConfirmNewEmLE_,
                                    validate=check(is_valid_email, "Please enter a valid email address.")),
            "social_link": ConfirmedInput("social link", ui.AS_EnterNewSocialLinkLE, ui.AS_ConfirmNewSocialLinkLE,
                                          validate=check(is_valid_social_link, "Invalid social media link.")),
        }

    def on_enter(self, **kwargs):
        self.clear_inputs()
        self.load_profile()

    def reset(self):
        self.clear_inputs()

    def clear_inputs(self):
        for field in self.inputs.values():
            field.clear()

    def load_profile(self):
        profile = self.call_api(self.api.users.profile, self.username)
        if profile is not None:
            self.show_profile(profile)

    def show_profile(self, profile):
        ui = self.ui
        ui.AS_Username.setText(profile["username"])
        ui.AS_Username2.setText(profile["username"])
        ui.AS_AgeDisplay.setText(str(profile["age"]))
        ui.AS_GenderDisplay.setText(profile["gender"] or "-")
        ui.AS_LocationDisplay.setText(profile["location"] or "-")
        ui.AS_SocialLinkDisplay.setText(profile["social_link"] or "-")
        ui.AS_EmailDisplay.setText(profile["email"] or "-")
        interests = profile["interests"]
        for number in range(1, 6):
            label = getattr(ui, f"AS_Preference{number}Display")
            label.setText(interests[number - 1] if number <= len(interests) else "")
        ui.AS_DefaultProfile.setPixmap(QPixmap(avatar_path(profile["avatar"])))

    def save_changes(self):
        try:
            changes = {key: field.read() for key, field in self.inputs.items()}
        except ValueError as problem:
            dialogs.error(self, str(problem))
            return
        changes = {key: value for key, value in changes.items() if value is not None}
        if not changes:
            dialogs.info(self, "Fill in a new password, email or social link first.")
            return

        profile = self.call_api(self.api.users.update, self.username, **changes)
        if profile is None:
            return
        self.clear_inputs()
        self.show_profile(profile)
        saved = ", ".join(self.inputs[key].name for key in changes)
        dialogs.info(self, f"Saved: {saved}.", "Changes Saved")

    def delete_account(self):
        if not dialogs.confirm(self, "Are you sure you want to delete your account? This can't be undone.",
                               "Delete Account"):
            return
        if self.call_api(self.api.users.delete, self.username) is not None:
            self.main_window.log_out("Your account has been deleted.")


class ChangeAvatarPage(BasePage):
    ui_class = Ui_ChangeProfile

    def connect_signals(self):
        options = {name: getattr(self.ui, f"CP_profile{number}")
                   for number, name in enumerate(AVATARS, start=1)}
        self.picker = AvatarPicker(options, preview=self.ui.CP_DefaultProfile)
        self.ui.CP_SaveChangesPB.clicked.connect(self.save)
        self.link(self.ui.CP_CancelChangesPB, Page.ACCOUNT)

    def on_enter(self, **kwargs):
        self.ui.CP_Username.setText(self.username)
        profile = self.call_api(self.api.users.profile, self.username)
        self.picker.select(profile["avatar"] if profile else None)

    def save(self):
        if not self.picker.selected:
            dialogs.error(self, "Please select a profile picture.", "No Selection")
            return
        if self.call_api(self.api.users.update, self.username, avatar=self.picker.selected) is not None:
            dialogs.info(self, "Your profile picture has been updated.", "Profile Updated")
            self.go_to(Page.ACCOUNT)
