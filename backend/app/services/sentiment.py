"""Sentiment analysis service.

Uses cardiffnlp/twitter-xlm-roberta-base-sentiment for multilingual
sentiment detection. Model is loaded once as a module-level singleton.
"""

import logging
from transformers import pipeline

logger = logging.getLogger(__name__)

# --- Module-level singleton: loaded once at process startup ---
logger.info("Loading sentiment analysis model...")
try:
    _sentiment_pipeline = pipeline(
        "sentiment-analysis",
        model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
        tokenizer="cardiffnlp/twitter-xlm-roberta-base-sentiment",
        device=-1,  # CPU
        top_k=None,  # Return all labels with scores
    )
    logger.info("Sentiment model loaded successfully")
except Exception as e:
    logger.error(f"Failed to load sentiment model: {e}")
    _sentiment_pipeline = None

# Map model labels to our standard labels
_LABEL_MAP = {
    "positive": "positive",
    "neutral": "neutral",
    "negative": "negative",
    # Some model versions use different label formats
    "LABEL_0": "negative",
    "LABEL_1": "neutral",
    "LABEL_2": "positive",
}


def analyze_sentiment(text: str) -> tuple[str, float]:
    """Analyze sentiment of text.

    Args:
        text: Comment text to analyze.

    Returns:
        Tuple of (sentiment_label, confidence_score).
        sentiment_label is one of: 'positive', 'neutral', 'negative'.
        confidence_score is a float between 0.0 and 1.0.
    """
    if _sentiment_pipeline is None:
        logger.warning("Sentiment model not loaded, returning neutral")
        return "neutral", 0.0

    try:
        # Truncate very long texts to avoid model issues
        truncated = text[:512] if len(text) > 512 else text
        results = _sentiment_pipeline(truncated)

        if isinstance(results[0], list):
            # top_k=None returns list of dicts
            scores = results[0]
        else:
            scores = results

        # Find highest scoring label
        best = max(scores, key=lambda x: x["score"])
        label = _LABEL_MAP.get(best["label"].lower(), best["label"].lower())
        confidence = round(float(best["score"]), 4)

        return label, confidence

    except Exception as e:
        logger.error(f"Sentiment analysis failed: {e}")
        return "neutral", 0.0
