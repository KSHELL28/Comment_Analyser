"""Structured JSON logging configuration."""

import logging
import json
import uuid
from datetime import datetime, timezone
from flask import g, request


class JSONFormatter(logging.Formatter):
    """JSON log formatter for structured logging."""

    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
            "request_id": getattr(g, "request_id", None) if self._has_request_context() else None,
        }

        if record.exc_info and record.exc_info[0] is not None:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry)

    @staticmethod
    def _has_request_context():
        try:
            _ = request.method
            return True
        except RuntimeError:
            return False


def setup_logging(app):
    """Configure structured JSON logging for the Flask application."""
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())

    # Set log level based on environment
    log_level = logging.DEBUG if app.debug else logging.INFO
    handler.setLevel(log_level)

    # Clear default handlers and add ours
    app.logger.handlers.clear()
    app.logger.addHandler(handler)
    app.logger.setLevel(log_level)

    # Request ID middleware
    @app.before_request
    def assign_request_id():
        g.request_id = str(uuid.uuid4())[:8]

    app.logger.info("Structured logging initialized")
