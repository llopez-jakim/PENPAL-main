"""Client for the PenPal REST API.

    api = PenPalApi()
    api.auth.log_in("traveler_jay24", "Journey@123")
    api.users.profile("traveler_jay24")
"""
import requests

from .errors import ApiError
from .http import DEFAULT_BASE_URL, HttpClient
from .resources import AuthApi, FriendsApi, UsersApi

__all__ = ["ApiError", "PenPalApi"]


class PenPalApi:
    def __init__(self, base_url=DEFAULT_BASE_URL):
        self.http = HttpClient(base_url)
        self.auth = AuthApi(self.http)
        self.users = UsersApi(self.http)
        self.friends = FriendsApi(self.http)

    def is_up(self):
        try:
            self.http.session.get(self.http.base_url + "/health", timeout=1)
            return True
        except requests.RequestException:
            return False
