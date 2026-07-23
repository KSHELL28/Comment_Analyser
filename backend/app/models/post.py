from datetime import datetime, timezone
from ..database.base import db


class Post(db.Model):
    """Post model — one post = one uploaded CSV."""

    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), default="pending")  # pending | processing | done
    total_comments = db.Column(db.Integer, default=0)
    analyzed_comments = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    comments = db.relationship("Comment", backref="post", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Post {self.id}: {self.title}>"
