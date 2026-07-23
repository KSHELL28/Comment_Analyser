"""Dashboard API routes."""

import logging
import math
from flask import Blueprint, request, jsonify
from sqlalchemy import func

from ..database.base import db
from ..models.post import Post
from ..models.comment import Comment
from ..models.analysis import Analysis
from ..services.report import generate_summary
from ..utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def get_dashboard():
    """Get dashboard statistics for a post.

    Query params:
        post_id (required): The post to get stats for.
    """
    post_id = request.args.get("post_id", type=int)
    if not post_id:
        return jsonify({"error": "missing_param", "detail": "post_id is required"}), 400

    post = db.session.get(Post, post_id)
    if not post:
        raise NotFoundError(f"Post {post_id} not found")

    # --- Total comments ---
    total = db.session.query(func.count(Comment.id)).filter(
        Comment.post_id == post_id
    ).scalar() or 0

    if total == 0:
        return jsonify({
            "total_comments": 0,
            "positive_pct": 0, "negative_pct": 0, "neutral_pct": 0,
            "avg_toxicity": 0, "most_toxic_comment_id": None,
            "most_frequent_category": "none",
            "threat_count": 0, "spam_count": 0, "bullying_count": 0,
            "summary": "No comments to analyze.",
            "sentiment_distribution": [],
            "category_counts": [],
            "toxicity_histogram": [],
        })

    # --- Sentiment distribution ---
    sentiment_counts = db.session.query(
        Analysis.sentiment, func.count(Analysis.id)
    ).join(
        Comment, Comment.id == Analysis.comment_id
    ).filter(
        Comment.post_id == post_id
    ).group_by(Analysis.sentiment).all()

    sentiment_map = {s: c for s, c in sentiment_counts if s is not None}
    analyzed_total = sum(sentiment_map.values()) or 1  # Avoid division by zero

    positive_count = sentiment_map.get("positive", 0)
    negative_count = sentiment_map.get("negative", 0)
    neutral_count = sentiment_map.get("neutral", 0)

    positive_pct = round(positive_count / analyzed_total * 100, 1)
    negative_pct = round(negative_count / analyzed_total * 100, 1)
    neutral_pct = round(neutral_count / analyzed_total * 100, 1)

    # --- Average toxicity ---
    avg_toxicity_result = db.session.query(
        func.avg(Analysis.toxicity_score)
    ).join(
        Comment, Comment.id == Analysis.comment_id
    ).filter(
        Comment.post_id == post_id
    ).scalar()
    avg_toxicity = round(float(avg_toxicity_result or 0), 4)

    # --- Most toxic comment ---
    most_toxic = db.session.query(
        Analysis.comment_id, Analysis.toxicity_score
    ).join(
        Comment, Comment.id == Analysis.comment_id
    ).filter(
        Comment.post_id == post_id
    ).order_by(Analysis.toxicity_score.desc()).first()

    most_toxic_comment_id = most_toxic[0] if most_toxic else None

    # --- Category counts ---
    category_results = db.session.query(
        Analysis.category, func.count(Analysis.id)
    ).join(
        Comment, Comment.id == Analysis.comment_id
    ).filter(
        Comment.post_id == post_id
    ).group_by(Analysis.category).all()

    category_map = {c: count for c, count in category_results if c is not None}
    # Most frequent category (excluding 'none')
    non_none_categories = {k: v for k, v in category_map.items() if k != "none"}
    most_frequent_category = max(non_none_categories, key=non_none_categories.get) if non_none_categories else "none"

    # Threat count
    threat_count = category_map.get("threat", 0)

    # --- Toxicity histogram (10 buckets: 0.0-0.1, 0.1-0.2, ..., 0.9-1.0) ---
    toxicity_scores = db.session.query(
        Analysis.toxicity_score
    ).join(
        Comment, Comment.id == Analysis.comment_id
    ).filter(
        Comment.post_id == post_id,
        Analysis.toxicity_score.isnot(None)
    ).all()

    histogram = [0] * 10
    for (score,) in toxicity_scores:
        bucket = min(int(score * 10), 9)  # Clamp 1.0 to bucket 9
        histogram[bucket] += 1

    toxicity_histogram = [
        {"range": f"{i/10:.1f}-{(i+1)/10:.1f}", "count": histogram[i]}
        for i in range(10)
    ]

    # --- Severity count for severe ---
    severe_count = db.session.query(func.count(Analysis.id)).join(
        Comment, Comment.id == Analysis.comment_id
    ).filter(
        Comment.post_id == post_id,
        Analysis.severity.in_(["high", "critical"])
    ).scalar() or 0

    # --- Generate summary ---
    stats = {
        "total_comments": total,
        "positive_pct": positive_pct,
        "negative_pct": negative_pct,
        "neutral_pct": neutral_pct,
        "avg_toxicity": avg_toxicity,
        "threat_count": threat_count,
        "severe_count": severe_count,
    }
    summary = generate_summary(stats)

    # --- Sentiment distribution for chart ---
    sentiment_distribution = [
        {"name": "Positive", "value": positive_count},
        {"name": "Negative", "value": negative_count},
        {"name": "Neutral", "value": neutral_count},
    ]

    # --- Category counts for chart ---
    category_counts = [
        {"name": cat, "count": count}
        for cat, count in category_map.items()
    ]

    return jsonify({
        "total_comments": total,
        "positive_pct": positive_pct,
        "negative_pct": negative_pct,
        "neutral_pct": neutral_pct,
        "avg_toxicity": avg_toxicity,
        "most_toxic_comment_id": most_toxic_comment_id,
        "most_frequent_category": most_frequent_category,
        "threat_count": threat_count,
        "spam_count": 0,
        "bullying_count": 0,
        "summary": summary,
        "sentiment_distribution": sentiment_distribution,
        "category_counts": category_counts,
        "toxicity_histogram": toxicity_histogram,
    })
