"""Severity calculation and category derivation.

Pure functions — no ML models, no side effects.
"""


def calculate_severity(toxicity_score: float, threat_score: float) -> str:
    """Calculate severity level from toxicity and threat scores.

    Thresholds (Section 8.6):
        < 0.20            → safe
        0.20 – 0.45       → low
        0.45 – 0.70       → medium
        0.70 – 0.90       → high
        >= 0.90           → critical

    Threat escalation: if threat >= 0.5, severity is at least 'high'.
    """
    # Base severity from toxicity score
    if toxicity_score >= 0.90:
        severity = "critical"
    elif toxicity_score >= 0.70:
        severity = "high"
    elif toxicity_score >= 0.45:
        severity = "medium"
    elif toxicity_score >= 0.20:
        severity = "low"
    else:
        severity = "safe"

    # Threat escalation: if threat is high, bump severity to at least 'high'
    if threat_score >= 0.5 and severity in ("safe", "low", "medium"):
        severity = "high"

    return severity


def derive_category(toxicity_scores: dict) -> str:
    """Derive the primary toxicity category from Detoxify sub-scores.

    Picks the highest-scoring sub-attribute above 0.5.
    If none exceed 0.5, returns 'none'.

    Section 8.7: sub-attributes are threat, insult, obscene,
    identity_attack, severe_toxicity.
    """
    CATEGORY_KEYS = [
        "threat",
        "insult",
        "obscene",
        "identity_attack",
        "severe_toxicity",
    ]

    best_key = None
    best_score = 0.5  # Threshold — must exceed this

    for key in CATEGORY_KEYS:
        score = toxicity_scores.get(key, 0.0)
        if score > best_score:
            best_score = score
            best_key = key

    return best_key if best_key else "none"
