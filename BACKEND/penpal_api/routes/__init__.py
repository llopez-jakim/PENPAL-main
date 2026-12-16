"""REST endpoints, grouped by resource. Each route only reads the request,
calls a service, and turns the result into JSON."""
from .friend_requests import create_friend_requests_blueprint
from .health import create_health_blueprint
from .session import create_session_blueprint
from .users import create_users_blueprint

__all__ = [
    "create_friend_requests_blueprint",
    "create_health_blueprint",
    "create_session_blueprint",
    "create_users_blueprint",
]
