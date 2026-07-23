"""Database session helpers for Flask request lifecycle."""

from flask import g
from .base import db


def get_db_session():
    """Get the database session scoped to the current request via flask.g."""
    if "db_session" not in g:
        g.db_session = db.session
    return g.db_session


def teardown_db_session(exception=None):
    """Clean up the database session at the end of a request."""
    session = g.pop("db_session", None)
    if session is not None:
        if exception:
            session.rollback()
        session.remove()
