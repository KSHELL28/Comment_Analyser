"""Pytest fixtures for backend tests."""

import pytest
from app.main import create_app
from app.database.base import db as _db


@pytest.fixture(scope="session")
def app():
    """Create a Flask application for testing."""
    app = create_app(testing=True)
    yield app


@pytest.fixture(scope="function")
def client(app):
    """Create a test client for the Flask application."""
    with app.test_client() as client:
        with app.app_context():
            _db.create_all()
            yield client
            _db.session.rollback()
            _db.drop_all()


@pytest.fixture(scope="function")
def db_session(app):
    """Provide a database session for tests."""
    with app.app_context():
        _db.create_all()
        yield _db.session
        _db.session.rollback()
        _db.drop_all()
