"""Upload API routes."""

import logging
from flask import Blueprint, request, jsonify, current_app

from ..database.base import db
from ..models.post import Post
from ..models.comment import Comment
from ..services.csv_parser import parse_csv
from ..schemas.upload import UploadResponse
from ..utils.exceptions import CSVValidationError

logger = logging.getLogger(__name__)

upload_bp = Blueprint("upload", __name__)


@upload_bp.route("/upload", methods=["POST"])
def upload_csv():
    """Upload a CSV file of comments for analysis.

    Expects multipart/form-data with a 'file' field containing a .csv file.
    Returns 202 with post_id and counts on success.
    """
    # --- Validate file presence ---
    if "file" not in request.files:
        raise CSVValidationError("No file provided")

    file = request.files["file"]
    if not file.filename:
        raise CSVValidationError("No file selected")

    # --- Parse CSV ---
    parsed_comments, skipped_count = parse_csv(file.stream, filename=file.filename)

    # --- Create Post ---
    # TODO(auth): Replace hardcoded user_id=1 with request-scoped user
    post = Post(
        user_id=1,
        title=file.filename,
        status="pending",
        total_comments=len(parsed_comments),
        analyzed_comments=0,
    )
    db.session.add(post)
    db.session.flush()  # Get post.id before inserting comments

    # --- Bulk insert comments ---
    comment_objects = [
        Comment(
            post_id=post.id,
            username=pc.username,
            comment_text=pc.comment_text,
        )
        for pc in parsed_comments
    ]
    db.session.add_all(comment_objects)
    db.session.commit()

    logger.info(
        f"Upload complete: post_id={post.id}, "
        f"ingested={len(parsed_comments)}, skipped={skipped_count}"
    )

    # --- Kick off background analysis (Phase 3 will implement this) ---
    _trigger_analysis(post.id)

    # --- Return 202 ---
    response = UploadResponse(
        post_id=post.id,
        comments_ingested=len(parsed_comments),
        comments_skipped=skipped_count,
    )
    return jsonify(response.model_dump()), 202


def _trigger_analysis(post_id: int):
    """Trigger background analysis for a post. Implemented in Phase 3."""
    try:
        from ..services.analyzer import comment_analyzer
        comment_analyzer.process_post_async(post_id, current_app._get_current_object())
    except ImportError:
        # Phase 3 not yet implemented — analysis will be triggered later
        logger.warning(f"Analyzer not available yet, skipping analysis for post {post_id}")
