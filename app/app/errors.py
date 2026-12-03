from flask import jsonify
from werkzeug.exceptions import HTTPException


class APIError(Exception):
    def __init__(self, message, status=400, code="bad_request"):
        super().__init__(message)
        self.message, self.status, self.code = message, status, code


def _error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def register_error_handlers(app):
    @app.errorhandler(APIError)
    def handle_api_error(err):
        return _error(err.code, err.message, err.status)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return _error(err.name.lower().replace(" ", "_"), err.description, err.code)

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        app.logger.exception("Unhandled error")
        return _error("internal_error", "An unexpected error occurred.", 500)
