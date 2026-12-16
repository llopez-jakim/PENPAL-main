"""HttpClient: sends JSON requests to the REST API and turns failures into ApiError."""
import requests

from .errors import ApiError

# 127.0.0.1, not localhost: on Windows localhost tries IPv6 first and adds ~2s per call.
DEFAULT_BASE_URL = "http://127.0.0.1:5000/api"


class HttpClient:
    def __init__(self, base_url=DEFAULT_BASE_URL, timeout=10):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()  # keeps the login cookie between calls

    def request(self, method, path, params=None, json=None):
        try:
            response = self.session.request(method, self.base_url + path, params=params,
                                            json=json, timeout=self.timeout)
        except requests.RequestException as exc:
            raise ApiError("Can't reach the PenPal server. Is it running?") from exc

        data = self._json(response)
        if not response.ok:
            raise ApiError(data.get("error") or f"Server error ({response.status_code})", response.status_code)
        return data

    @staticmethod
    def _json(response):
        if not response.content:
            return {}
        try:
            return response.json()
        except ValueError:
            return {}

    def get(self, path, **params):
        return self.request("GET", path, params=params)

    def post(self, path, json=None):
        return self.request("POST", path, json=json or {})

    def patch(self, path, json):
        return self.request("PATCH", path, json=json)

    def delete(self, path):
        return self.request("DELETE", path)
