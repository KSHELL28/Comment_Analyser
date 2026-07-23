from datetime import datetime, timezone
from ..database.base import db


class User(db.Model):
    """User model — placeholder for future auth implementation."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)  # Populated when auth is implemented
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    posts = db.relationship("Post", backref="user", lazy="dynamic")

    def __repr__(self):
        return f"<User {self.id}: {self.name}>"
