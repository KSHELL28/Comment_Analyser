"""Toxicity detection service.

Uses Detoxify ('original' model) for toxicity scoring.
Model is loaded once as a module-level singleton.
"""

import logging
from detoxify import Detoxify

logger = logging.getLogger(__name__)

# --- Module-level singleton: loaded once at process startup ---
logger.info("Loading toxicity detection model...")
try:
    _detox_model = Detoxify('original', device='cpu')
    logger.info("Toxicity model loaded successfully")
except Exception as e:
    logger.error(f"Failed to load toxicity model: {e}")
    _detox_model = None


def analyze_toxicity(text: str) -> dict:
    """Analyze toxicity of text.

    Args:
        text: Comment text to analyze.

    Returns:
        Dict with keys: toxicity, severe_toxicity, obscene, threat, insult,
        identity_attack. All values are floats between 0.0 and 1.0.
    """
    if _detox_model is None:
        logger.warning("Toxicity model not loaded, returning zeros")
        return {
            "toxicity": 0.0,
            "severe_toxicity": 0.0,
            "obscene": 0.0,
            "threat": 0.0,
            "insult": 0.0,
            "identity_attack": 0.0,
        }

    try:
        results = _detox_model.predict(text)
        # Detoxify returns dict of float values for single text
        return {
            "toxicity": round(float(results["toxicity"]), 4),
            "severe_toxicity": round(float(results["severe_toxicity"]), 4),
            "obscene": round(float(results["obscene"]), 4),
            "threat": round(float(results["threat"]), 4),
            "insult": round(float(results["insult"]), 4),
            "identity_attack": round(float(results["identity_attack"]), 4),
        }

    except Exception as e:
        logger.error(f"Toxicity analysis failed: {e}")
        return {
            "toxicity": 0.0,
            "severe_toxicity": 0.0,
            "obscene": 0.0,
            "threat": 0.0,
            "insult": 0.0,
            "identity_attack": 0.0,
        }
