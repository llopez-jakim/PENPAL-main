from flask import Blueprint, jsonify


def create_health_blueprint():
    bp = Blueprint("health", __name__)

    @bp.get("/health")
    def health():
        """The desktop app polls this to know the server is up."""
        return jsonify({"status": "ok"})

    return bp
