"""/friend-requests: send one (POST) and answer one (PATCH)."""
from flask import Blueprint, jsonify, request

from ..security import current_username, login_required


def create_friend_requests_blueprint(friend_service):
    bp = Blueprint("friend_requests", __name__, url_prefix="/friend-requests")

    @bp.post("")
    @login_required
    def send():
        data = request.get_json(silent=True) or {}
        created = friend_service.send_request(current_username(), data.get("to_user"))
        return jsonify({"friend_request": created}), 201

    @bp.patch("/<int:request_id>")
    @login_required
    def answer(request_id):
        data = request.get_json(silent=True) or {}
        updated = friend_service.answer_request(request_id, current_username(), data.get("status"))
        return jsonify({"friend_request": updated})

    return bp
