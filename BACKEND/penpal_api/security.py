"""Who is logged in, and decorators that protect routes."""
from functools import wraps

from flask import session

from .errors import Forbidden, Unauthorized


def current_username():
    return session.get("username")


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not current_username():
            raise Unauthorized("Please log in first.")
        return view(*args, **kwargs)
    return wrapper


def owner_only(view):
    """For /users/<username>/... routes: only that user may use them."""
    @wraps(view)
    @login_required
    def wrapper(*args, username, **kwargs):
        if username != current_username():
            raise Forbidden("You can only access your own account.")
        return view(*args, username=username, **kwargs)
    return wrapper
