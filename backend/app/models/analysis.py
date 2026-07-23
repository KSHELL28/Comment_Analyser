from datetime import datetime, timezone
from ..database.base import db


class Analysis(db.Model):
    """Analysis model — AI analysis results for a comment."""

    __tablename__ = "analysis"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    comment_id = db.Column(
        db.Integer, db.ForeignKey("comments.id"), unique=True, nullable=False, index=True
    )

    # Sentiment
    sentiment = db.Column(db.String(20), nullable=True, index=True)  # positive | neutral | negative
    sentiment_confidence = db.Column(db.Float, nullable=True)

    # Toxicity (Detoxify scores, all 0.0 - 1.0)
    toxicity_score = db.Column(db.Float, nullable=True)
    severe_toxicity = db.Column(db.Float, nullable=True)
    threat = db.Column(db.Float, nullable=True)
    insult = db.Column(db.Float, nullable=True)
    obscene = db.Column(db.Float, nullable=True)
    identity_attack = db.Column(db.Float, nullable=True)

    # Derived fields
    category = db.Column(db.String(30), nullable=True)  # threat | insult | obscene | identity_attack | severe_toxicity | none
    severity = db.Column(db.String(10), nullable=True, index=True)  # safe | low | medium | high | critical
    language = db.Column(db.String(10), nullable=True)  # english | hindi | hinglish

    processed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Analysis {self.id} for Comment {self.comment_id}>"
