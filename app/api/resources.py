"""One class per REST resource. Pages and components call these."""
from urllib.parse import quote

from .errors import ApiError


def user_path(username):
    return f"/users/{quote(username, safe='')}"


class AuthApi:
    """/session"""

    def __init__(self, http):
        self.http = http

    def log_in(self, username, password):
        """Return {'user_id', 'username'}."""
        return self.http.post("/session", {"username": username, "password": password})["user"]

    def log_out(self):
        self.http.delete("/session")
        return True


class UsersApi:
    """/users"""

    def __init__(self, http):
        self.http = http

    def sign_up(self, **fields):
        """fields: username, password, age, gender, location, email, social_link, interests."""
        return self.http.post("/users", fields)["user"]

    def profile(self, username):
        return self.http.get(user_path(username))["user"]

    def update(self, username, **changes):
        """changes: any of email, social_link, avatar, password."""
        return self.http.patch(user_path(username), changes)["user"]

    def delete(self, username):
        self.http.delete(user_path(username))
        return True

    def next_suggestion(self, username, exclude=()):
        """The next user to suggest, or None when there is nobody left."""
        try:
            return self.http.get(user_path(username) + "/suggestions/next", exclude=list(exclude))["user"]
        except ApiError as exc:
            if exc.status == 404:
                return None
            raise


class FriendsApi:
    """/users/<username>/friends, /users/<username>/friend-requests, /friend-requests"""

    def __init__(self, http):
        self.http = http

    def friends(self, username):
        return self.http.get(user_path(username) + "/friends")["friends"]

    def incoming_requests(self, username):
        """Pending requests sent to this user: [{'id', 'from_user', 'to_user', 'status'}]."""
        return self.http.get(user_path(username) + "/friend-requests", direction="incoming")["friend_requests"]

    def outgoing_requests(self, username):
        """Every request this user has sent."""
        return self.http.get(user_path(username) + "/friend-requests", direction="outgoing")["friend_requests"]

    def send_request(self, to_user):
        return self.http.post("/friend-requests", {"to_user": to_user})["friend_request"]

    def accept(self, request_id):
        return self.http.patch(f"/friend-requests/{request_id}", {"status": "accepted"})["friend_request"]

    def decline(self, request_id):
        return self.http.patch(f"/friend-requests/{request_id}", {"status": "rejected"})["friend_request"]
