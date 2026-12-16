"""Friend menu: answer friend requests and see your friends."""
from FriendMenu import Ui_FriendMenu

from app import dialogs
from app.components import NavBar, SlotList
from app.pages.base import BasePage

REQUEST_ROWS = 10  # rows for friend requests in the design
FRIEND_ROWS = 12   # rows for friends in the design


class FriendMenuPage(BasePage):
    ui_class = Ui_FriendMenu

    def widgets(self, pattern, count):
        return [getattr(self.ui, pattern.format(number)) for number in range(1, count + 1)]

    def connect_signals(self):
        ui = self.ui
        NavBar(self.main_window, home=ui.FM_HomePB, profile=ui.FM_ProfilePB, logout=ui.FM_LogOutPB)
        self.requests = SlotList(
            self.widgets("FM_FriendRequest{}", REQUEST_ROWS),
            accept=self.widgets("FM_Accept{}PB", REQUEST_ROWS),
            decline=self.widgets("FM_Decline{}PB", REQUEST_ROWS),
        )
        self.requests.on("accept", lambda request: self.answer(request, accept=True))
        self.requests.on("decline", lambda request: self.answer(request, accept=False))
        self.friends = SlotList(self.widgets("FM_AcceptedFriend{}", FRIEND_ROWS))

    def on_enter(self, **kwargs):
        self.refresh()

    def reset(self):
        self.requests.set_items([])
        self.friends.set_items([])

    def refresh(self):
        incoming = self.call_api(self.api.friends.incoming_requests, self.username)
        friends = self.call_api(self.api.friends.friends, self.username) if incoming is not None else None
        self.requests.set_items(incoming or [], text=lambda request: request["from_user"])
        self.friends.set_items(friends or [])

    def answer(self, request, accept):
        answer = self.api.friends.accept if accept else self.api.friends.decline
        if self.call_api(answer, request["id"]) is not None:
            verb = "accepted" if accept else "declined"
            dialogs.info(self, f"Friend request from {request['from_user']} {verb}.")
            self.refresh()
