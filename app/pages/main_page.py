"""Main page: browse suggested users and add them as friends."""
from MAINPAGE import Ui_Main_Page
from NotificationPage import NotificationWindow

from app import dialogs
from app.components import NavBar, UserCard
from app.pages.base import BasePage


class MainPage(BasePage):
    ui_class = Ui_Main_Page

    def __init__(self, main_window):
        self.shown = []  # usernames already suggested this round
        super().__init__(main_window)

    def connect_signals(self):
        ui = self.ui
        NavBar(self.main_window, menu=ui.MP_MenuPB, profile=ui.MP_ProfilePB, logout=ui.MP_LogoutPB)
        self.card = UserCard(
            name=ui.MP_Username, age=ui.MP_Age, gender=ui.MP_Gender, location=ui.MP_Location,
            summary=ui.MP_Preference, interest_labels=ui.interest_labels,
            mutual_label=ui.MP_MutualFriends, mutual_button=ui.MP_ViewMutualFriendsButton,
        )
        self.notifications = NotificationWindow(self)
        ui.MP_LeftArrow.clicked.connect(self.skip)
        ui.MP_RightArrow.clicked.connect(self.add_friend)
        ui.MP_NotificationPB.clicked.connect(self.show_notifications)
        self.show_user(None)

    def on_enter(self, **kwargs):
        self.ui.MP_UPusername.setText(self.username)
        if self.card.user is None:
            self.load_next()

    def reset(self):
        self.shown = []
        self.show_user(None)

    # Suggestions ------------------------------------------------------------

    def show_user(self, user):
        if user:
            self.card.show(user)
        else:
            self.card.clear()
        self.ui.MP_LeftArrow.setEnabled(user is not None)
        self.ui.MP_RightArrow.setEnabled(user is not None)

    def load_next(self):
        user = self.call_api(self.api.users.next_suggestion, self.username, self.shown)
        if user is not None:
            self.shown.append(user["username"])
            self.show_user(user)
            return

        self.show_user(None)
        if not self.shown:
            dialogs.info(self, "There are no users to suggest right now. Check back later!")
        elif dialogs.confirm(self, "You've seen everyone for now. Do you want to browse again?", "No more users"):
            self.shown = []
            self.load_next()

    def skip(self):
        if self.card.user:
            self.load_next()

    def add_friend(self):
        if not self.card.user:
            return
        name = self.card.user["username"]
        if self.call_api(self.api.friends.send_request, name) is not None:
            dialogs.info(self, f"{name} added!")
            self.load_next()

    # Notifications ----------------------------------------------------------

    def show_notifications(self):
        friends_api = self.api.friends
        sent = self.call_api(friends_api.outgoing_requests, self.username)
        friends = self.call_api(friends_api.friends, self.username) if sent is not None else None
        incoming = self.call_api(friends_api.incoming_requests, self.username) if friends is not None else None
        if incoming is None:
            return
        self.notifications.set_users_added_notification([request["to_user"] for request in sent])
        self.notifications.set_accepted_requests_notification(friends)
        self.notifications.set_pending_requests_notification([request["from_user"] for request in incoming])
        self.notifications.exec_()
