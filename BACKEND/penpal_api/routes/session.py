"""/session: log in (POST) and log out (DELETE)."""
from flask import Blueprint, jsonify, request, session


def create_session_blueprint(auth_service):
    bp = Blueprint("session", __name__)

    @bp.post("/session")
    def log_in():
        data = request.get_json(silent=True) or {}
        user = auth_service.authenticate(data.get("username"), data.get("password"))
        session.clear()
        session["user_id"] = user["user_id"]
        session["username"] = user["username"]
        return jsonify({"user": user})

    @bp.delete("/session")
    def log_out():
        session.clear()
        return "", 204

    return bp
