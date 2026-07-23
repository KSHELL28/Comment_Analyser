"""Report generation service.

Generates a programmatic AI summary from aggregate stats.
Designed so Gemini API can replace this as a one-file change.
"""

import logging

logger = logging.getLogger(__name__)


def generate_summary(stats: dict) -> str:
    """Generate a text summary from dashboard statistics.

    Args:
        stats: Dict with keys like positive_pct, negative_pct, neutral_pct,
               avg_toxicity, threat_count, total_comments, etc.

    Returns:
        Human-readable summary string.
    """
    total = stats.get("total_comments", 0)
    if total == 0:
        return "No comments to analyze."

    positive_pct = stats.get("positive_pct", 0)
    negative_pct = stats.get("negative_pct", 0)
    neutral_pct = stats.get("neutral_pct", 0)
    avg_toxicity = stats.get("avg_toxicity", 0)
    threat_count = stats.get("threat_count", 0)
    severe_count = stats.get("severe_count", 0)

    # Determine overall reaction
    if positive_pct >= 50:
        reaction = "positive"
    elif negative_pct >= 40:
        reaction = "negative"
    else:
        reaction = "mixed"

    # Determine discussion tone
    if avg_toxicity < 0.2:
        tone = "supportive"
    elif avg_toxicity > 0.5:
        tone = "critical"
    else:
        tone = "neutral"

    parts = [
        f"Overall audience reaction was {reaction}.",
    ]

    if severe_count > 0:
        parts.append(f"{severe_count} comment{'s' if severe_count != 1 else ''} were classified as severe toxicity.")

    if threat_count > 0:
        parts.append(f"{threat_count} comment{'s' if threat_count != 1 else ''} contained threats.")

    parts.append(f"Most discussions were {tone}.")

    return " ".join(parts)
