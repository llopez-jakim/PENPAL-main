"""Repositories hold all the SQL. Services call them; routes never touch the database."""
from .friend_repository import FriendRepository
from .user_repository import UserRepository

__all__ = ["FriendRepository", "UserRepository"]
