"""AuthService: checks passwords."""
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from ..errors import Unauthorized

INVALID_LOGIN = "Invalid username or password."


class AuthService:
    def __init__(self, users, hasher=None):
        self.users = users
        self.hasher = hasher or PasswordHasher()

    def hash_password(self, password):
        return self.hasher.hash(password)

    def authenticate(self, username, password):
        """Return {'user_id', 'username'} if the password is right."""
        credentials = self.users.find_credentials(username or "")
        if credentials is None:
            raise Unauthorized(INVALID_LOGIN)
        try:
            self.hasher.verify(credentials["password_hash"], password or "")
        except (VerificationError, InvalidHashError):
            raise Unauthorized(INVALID_LOGIN) from None
        return {"user_id": credentials["id"], "username": credentials["username"]}
