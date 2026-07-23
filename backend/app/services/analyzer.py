"""Comment analysis orchestrator.

CommentAnalyzer is the single entry point for AI analysis.
API routes call ONLY CommentAnalyzer — never HuggingFace/Detoxify directly.
"""

import logging
import atexit
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone

from ..config import settings

logger = logging.getLogger(__name__)


@dataclass
class AnalysisResult:
    """Result of analyzing a single comment."""
    sentiment: str
    sentiment_confidence: float
    toxicity_score: float
    severe_toxicity: float
    threat: float
    insult: float
    obscene: float
    identity_attack: float
    category: str
    severity: str
    language: str


class CommentAnalyzer:
    """Orchestrates the full AI analysis pipeline for comments."""

    def __init__(self):
        self._executor = ThreadPoolExecutor(
            max_workers=settings.ANALYSIS_THREAD_POOL_SIZE,
            thread_name_prefix="analysis",
        )
        atexit.register(lambda: self._executor.shutdown(wait=False))
        logger.info("CommentAnalyzer initialized")

    def analyze(self, comment_text: str) -> AnalysisResult:
        """Run the full analysis pipeline on a single comment.

        Pipeline: Language Detection → Sentiment → Toxicity → Severity/Category

        Args:
            comment_text: The text to analyze.

        Returns:
            AnalysisResult with all computed fields.
        """
        from .language import detect_language
        from .sentiment import analyze_sentiment
        from .toxicity import analyze_toxicity
        from .severity import calculate_severity, derive_category

        # Step 1: Language detection
        language = detect_language(comment_text)

        # Step 2: Sentiment analysis
        sentiment, sentiment_confidence = analyze_sentiment(comment_text)

        # Step 3: Toxicity analysis
        tox_scores = analyze_toxicity(comment_text)

        # Step 4: Severity and category derivation
        severity = calculate_severity(tox_scores["toxicity"], tox_scores["threat"])
        category = derive_category(tox_scores)

        return AnalysisResult(
            sentiment=sentiment,
            sentiment_confidence=sentiment_confidence,
            toxicity_score=tox_scores["toxicity"],
            severe_toxicity=tox_scores["severe_toxicity"],
            threat=tox_scores["threat"],
            insult=tox_scores["insult"],
            obscene=tox_scores["obscene"],
            identity_attack=tox_scores["identity_attack"],
            category=category,
            severity=severity,
            language=language,
        )

    def process_post(self, post_id: int, app):
        """Process all comments for a post. Runs inside app context.

        Args:
            post_id: The post ID to process.
            app: The Flask application (for pushing app context in background thread).
        """
        with app.app_context():
            from ..database.base import db
            from ..models.post import Post
            from ..models.comment import Comment
            from ..models.analysis import Analysis

            try:
                post = db.session.get(Post, post_id)
                if not post:
                    logger.error(f"Post {post_id} not found")
                    return

                # Mark as processing
                post.status = "processing"
                db.session.commit()

                comments = Comment.query.filter_by(post_id=post_id).all()
                analyzed_count = 0

                for comment in comments:
                    # Skip if already analyzed
                    existing = Analysis.query.filter_by(comment_id=comment.id).first()
                    if existing:
                        analyzed_count += 1
                        continue

                    try:
                        result = self.analyze(comment.comment_text)

                        analysis = Analysis(
                            comment_id=comment.id,
                            sentiment=result.sentiment,
                            sentiment_confidence=result.sentiment_confidence,
                            toxicity_score=result.toxicity_score,
                            severe_toxicity=result.severe_toxicity,
                            threat=result.threat,
                            insult=result.insult,
                            obscene=result.obscene,
                            identity_attack=result.identity_attack,
                            category=result.category,
                            severity=result.severity,
                            language=result.language,
                            processed_at=datetime.now(timezone.utc),
                        )
                        db.session.add(analysis)
                        analyzed_count += 1

                        # Update progress
                        post.analyzed_comments = analyzed_count
                        db.session.commit()

                        logger.info(
                            f"Analyzed comment {comment.id}: "
                            f"sentiment={result.sentiment}, "
                            f"toxicity={result.toxicity_score:.3f}, "
                            f"severity={result.severity}"
                        )

                    except Exception as e:
                        logger.error(f"Failed to analyze comment {comment.id}: {e}")
                        db.session.rollback()
                        continue

                # Mark as done
                post.status = "done"
                post.analyzed_comments = analyzed_count
                db.session.commit()

                logger.info(f"Post {post_id} analysis complete: {analyzed_count}/{len(comments)} comments")

            except Exception as e:
                logger.error(f"Post {post_id} analysis failed: {e}")
                try:
                    post = db.session.get(Post, post_id)
                    if post:
                        post.status = "done"  # Mark done even on failure to avoid stuck state
                        db.session.commit()
                except Exception:
                    pass

    def process_post_async(self, post_id: int, app):
        """Submit post processing to background thread pool.

        Args:
            post_id: The post ID to process.
            app: The Flask application object.
        """
        logger.info(f"Submitting post {post_id} for background analysis")
        self._executor.submit(self.process_post, post_id, app)


# Module-level singleton
comment_analyzer = CommentAnalyzer()
