from flask import jsonify
from werkzeug.exceptions import HTTPException
from marshmallow import ValidationError


class ApiError(Exception):
    """Erreur métier applicative avec code HTTP explicite."""

    def __init__(self, message, status_code=400, payload=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload or {}


def _error_body(code, message, details=None):
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return body


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(err):
        return jsonify(_error_body(err.status_code, err.message, err.payload)), err.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(err):
        return jsonify(_error_body(422, "Donnees invalides", err.messages)), 422

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify(_error_body(err.code, err.description)), err.code

    @app.errorhandler(Exception)
    def handle_uncaught_error(err):
        app.logger.exception("Erreur non geree")
        return jsonify(_error_body(500, "Erreur interne du serveur")), 500
