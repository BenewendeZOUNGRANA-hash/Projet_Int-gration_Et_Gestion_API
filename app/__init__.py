import os
import logging
from flask import Flask, jsonify, request
from flasgger import Swagger

from app.config import config_by_name
from app.extensions import db, migrate, ma, jwt, cors, limiter
from app.errors import register_error_handlers
from app.routes import register_blueprints


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": os.environ.get("CORS_ORIGINS", "*")}})
    limiter.init_app(app)

    if app.config.get("DEBUG"):
        app.config["SWAGGER"]["specs_route"] = "/docs/"
        Swagger(app)

    register_error_handlers(app)
    register_blueprints(app)

    # Journalisation simple des requetes
    logging.basicConfig(level=logging.INFO)

    @app.after_request
    def log_and_secure(response):
        app.logger.info("%s %s -> %s", request.method, request.path, response.status_code)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.route("/")
    def index():
        return jsonify(service="Bibliotheque API", version="v1", docs="/docs/")

    return app
