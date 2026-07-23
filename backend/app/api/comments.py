"""Comments and post status API routes."""

import logging
from flask import Blueprint, request, jsonify
from sqlalchemy import asc, desc

from ..database.base import db
from ..models.post import Post
from ..models.comment import Comment
from ..models.analysis import Analysis
from ..utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

comments_bp = Blueprint("comments", __name__)


@comments_bp.route("/posts/<int:post_id>/status")
def get_post_status(post_id):
    """Get the processing status of a post."""
    post = db.session.get(Post, post_id)
    if not post:
        raise NotFoundError(f"Post {post_id} not found")

    return jsonify({
        "post_id": post.id,
        "status": post.status,
        "analyzed": post.analyzed_comments,
        "total": post.total_comments,
    })


@comments_bp.route("/comments")
def get_comments():
    """Get comments with optional filters and sorting.

    Query params:
        post_id (required): Filter by post
        sentiment: positive | neutral | negative
        severity: safe | low | medium | high | critical
        category: threat | insult | obscene | identity_attack | severe_toxicity | none
        language: english | hindi | hinglish
        username: Filter by username (partial match)
        q: Free-text keyword search in comment text
        sort: toxicity_asc | toxicity_desc | created_at_asc | created_at_desc | username_asc | username_desc
    """
    post_id = request.args.get("post_id", type=int)
    if not post_id:
        return jsonify({"error": "missing_param", "detail": "post_id is required"}), 400

    # Verify post exists
    post = db.session.get(Post, post_id)
    if not post:
        raise NotFoundError(f"Post {post_id} not found")

    # Build query with outer join to analysis
    query = db.session.query(Comment, Analysis).outerjoin(
        Analysis, Comment.id == Analysis.comment_id
    ).filter(Comment.post_id == post_id)

    # --- Apply filters ---
    sentiment = request.args.get("sentiment")
    if sentiment:
        query = query.filter(Analysis.sentiment == sentiment)

    severity = request.args.get("severity")
    if severity:
        query = query.filter(Analysis.severity == severity)

    category = request.args.get("category")
    if category:
        query = query.filter(Analysis.category == category)

    language = request.args.get("language")
    if language:
        query = query.filter(Analysis.language == language)

    username = request.args.get("username")
    if username:
        query = query.filter(Comment.username.ilike(f"%{username}%"))

    keyword = request.args.get("q")
    if keyword:
        query = query.filter(Comment.comment_text.ilike(f"%{keyword}%"))

    # --- Sorting ---
    sort = request.args.get("sort", "created_at_desc")
    sort_map = {
        "toxicity_asc": asc(Analysis.toxicity_score),
        "toxicity_desc": desc(Analysis.toxicity_score),
        "created_at_asc": asc(Comment.created_at),
        "created_at_desc": desc(Comment.created_at),
        "username_asc": asc(Comment.username),
        "username_desc": desc(Comment.username),
    }
    order = sort_map.get(sort, desc(Comment.created_at))
    query = query.order_by(order)

    # Execute query
    results = query.all()

    items = []
    for comment, analysis in results:
        item = {
            "id": comment.id,
            "username": comment.username,
            "comment": comment.comment_text,
            "sentiment": analysis.sentiment if analysis else None,
            "sentiment_confidence": analysis.sentiment_confidence if analysis else None,
            "toxicity_score": analysis.toxicity_score if analysis else None,
            "severity": analysis.severity if analysis else None,
            "category": analysis.category if analysis else None,
            "language": analysis.language if analysis else None,
        }
        items.append(item)

    return jsonify({
        "total": len(items),
        "items": items,
    })


@comments_bp.route("/analysis/<int:comment_id>")
def get_analysis(comment_id):
    """Get full analysis for a specific comment."""
    analysis = Analysis.query.filter_by(comment_id=comment_id).first()
    if not analysis:
        raise NotFoundError(f"Analysis for comment {comment_id} not found")

    return jsonify({
        "id": analysis.id,
        "comment_id": analysis.comment_id,
        "sentiment": analysis.sentiment,
        "sentiment_confidence": analysis.sentiment_confidence,
        "toxicity_score": analysis.toxicity_score,
        "severe_toxicity": analysis.severe_toxicity,
        "threat": analysis.threat,
        "insult": analysis.insult,
        "obscene": analysis.obscene,
        "identity_attack": analysis.identity_attack,
        "category": analysis.category,
        "severity": analysis.severity,
        "language": analysis.language,
        "processed_at": analysis.processed_at.isoformat() if analysis.processed_at else None,
    })
