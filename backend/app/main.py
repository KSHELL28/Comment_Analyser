"""Flask application factory."""

from flask import Flask, jsonify
from flask_cors import CORS

from .config import settings
from .database.base import db
from .utils.logging import setup_logging
from .utils.exceptions import AppError


def create_app(testing=False):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # --- Configuration ---
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.SQLALCHEMY_DATABASE_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = settings.SQLALCHEMY_TRACK_MODIFICATIONS
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = settings.SQLALCHEMY_ENGINE_OPTIONS
    app.config["MAX_CONTENT_LENGTH"] = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if testing:
        app.config["TESTING"] = True
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    # --- CORS ---
    CORS(app, resources={r"/*": {"origins": "*"}})

    # --- Extensions ---
    db.init_app(app)

    # --- Logging ---
    setup_logging(app)

    # --- Register Blueprints ---
    from .api.upload import upload_bp
    from .api.comments import comments_bp
    from .api.dashboard import dashboard_bp

    app.register_blueprint(upload_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(dashboard_bp)

    # --- Error Handlers ---
    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(422)
    def handle_unprocessable(error):
        return jsonify({"error": "validation_error", "detail": str(error)}), 422

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({"error": "not_found", "detail": "Resource not found"}), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        app.logger.exception("Unhandled exception")
        return jsonify({"error": "internal_error", "detail": "An internal server error occurred"}), 500

    # --- Teardown ---
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db.session.remove()

    # --- Health Check ---
    @app.route("/health")
    def health_check():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"status": "ok", "database": "connected"}), 200
        except Exception as e:
            app.logger.error(f"Health check failed: {e}")
            return jsonify({"status": "error", "database": "disconnected"}), 500

    # --- Create tables / seed default user ---
    with app.app_context():
        db.create_all()
        _seed_default_user(app)

    return app


def _seed_default_user(app):
    """Seed a default user for single-user mode. TODO(auth): replace with real auth."""
    from .models.user import User

    existing = db.session.query(User).filter_by(id=1).first()
    if not existing:
        default_user = User(
            id=1,
            name="Default User",
            email="default@safecomments.local",
        )
        db.session.add(default_user)
        db.session.commit()
        app.logger.info("Seeded default user (id=1)")
