"""/users: accounts, plus each user's suggestions, friends and friend requests."""
from flask import Blueprint, jsonify, request, session

from ..security import owner_only


def create_users_blueprint(user_service, friend_service, recommendation_service):
    bp = Blueprint("users", __name__, url_prefix="/users")

    @bp.post("")
    def sign_up():
        profile = user_service.register(request.get_json(silent=True) or {})
        return jsonify({"user": profile}), 201

    @bp.get("/<username>")
    @owner_only
    def get_profile(username):
        return jsonify({"user": user_service.profile(username)})

    @bp.patch("/<username>")
    @owner_only
    def update_profile(username):
        profile = user_service.update(username, request.get_json(silent=True) or {})
        return jsonify({"user": profile})

    @bp.delete("/<username>")
    @owner_only
    def delete_account(username):
        user_service.delete(username)
        session.clear()
        return "", 204

    @bp.get("/<username>/suggestions/next")
    @owner_only
    def next_suggestion(username):
        """?exclude=name&exclude=name skips users already shown."""
        suggestion = recommendation_service.next_for(username, request.args.getlist("exclude"))
        return jsonify({"user": suggestion})

    @bp.get("/<username>/friends")
    @owner_only
    def friends(username):
        return jsonify({"friends": friend_service.friends_of(username)})

    @bp.get("/<username>/friend-requests")
    @owner_only
    def friend_requests(username):
        """?direction=incoming (pending, sent to you) or outgoing (all you sent)."""
        direction = request.args.get("direction", "incoming")
        return jsonify({"friend_requests": friend_service.requests_of(username, direction)})

    return bp
