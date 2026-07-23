from datetime import datetime, timezone
from ..database.base import db


class Comment(db.Model):
    """Comment model — individual comment from a CSV upload."""

    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)
    username = db.Column(db.String(255), nullable=False)
    comment_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    analysis = db.relationship("Analysis", backref="comment", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Comment {self.id} by {self.username}>"
