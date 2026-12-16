"""PenPal REST API.

Layers, from the outside in:
    routes/        HTTP: read the request, return JSON
    services/      business rules (validation, permissions)
    repositories/  SQL
    database.py    MySQL connections
"""
import logging
import os

import mysql.connector
from flask import Flask, jsonify
from flask_session import Session

from .config import Config
from .database import Database
from .errors import ApiError
from .repositories import FriendRepository, UserRepository
from .routes import (create_friend_requests_blueprint, create_health_blueprint,
                     create_session_blueprint, create_users_blueprint)
from .services import AuthService, FriendService, RecommendationService, UserService

API_PREFIX = "/api"
log = logging.getLogger(__name__)


def create_app(config=None):
    config = config or Config.from_env()

    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=config.secret_key,
        SESSION_TYPE="filesystem",
        SESSION_FILE_DIR=os.path.join(os.getcwd(), "flask_session"),
        SESSION_PERMANENT=False,
    )
    Session(app)

    db = Database(config.database)
    db.init_app(app)

    # Wire the layers together (dependency injection by hand).
    users = UserRepository(db)
    friends = FriendRepository(db)
    auth_service = AuthService(users)
    user_service = UserService(users, auth_service)
    friend_service = FriendService(users, friends)
    recommendation_service = RecommendationService(users, friends)

    for blueprint in (
        create_health_blueprint(),
        create_session_blueprint(auth_service),
        create_users_blueprint(user_service, friend_service, recommendation_service),
        create_friend_requests_blueprint(friend_service),
    ):
        app.register_blueprint(blueprint, url_prefix=API_PREFIX + (blueprint.url_prefix or ""))

    register_error_handlers(app)
    app.extensions["penpal_db"] = db
    return app


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return jsonify({"error": error.message}), error.status

    @app.errorhandler(mysql.connector.Error)
    def handle_database_error(error):
        log.error("Database error: %s", error)
        return jsonify({"error": "Database error occurred. Please try again later."}), 500

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "Not found."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify({"error": "Method not allowed."}), 405
