"""Tests for analysis pipeline components."""

import pytest
from app.services.severity import calculate_severity, derive_category


class TestSeverityCalculation:
    """Tests for severity thresholds."""

    def test_safe_threshold(self):
        assert calculate_severity(0.05, 0.0) == "safe"
        assert calculate_severity(0.19, 0.0) == "safe"

    def test_low_threshold(self):
        assert calculate_severity(0.20, 0.0) == "low"
        assert calculate_severity(0.44, 0.0) == "low"

    def test_medium_threshold(self):
        assert calculate_severity(0.45, 0.0) == "medium"
        assert calculate_severity(0.69, 0.0) == "medium"

    def test_high_threshold(self):
        assert calculate_severity(0.70, 0.0) == "high"
        assert calculate_severity(0.89, 0.0) == "high"

    def test_critical_threshold(self):
        assert calculate_severity(0.90, 0.0) == "critical"
        assert calculate_severity(1.0, 0.0) == "critical"

    def test_threat_escalation_from_safe(self):
        """High threat should escalate safe to at least high."""
        assert calculate_severity(0.1, 0.5) == "high"

    def test_threat_escalation_from_medium(self):
        """High threat should escalate medium to at least high."""
        assert calculate_severity(0.5, 0.6) == "high"

    def test_threat_does_not_downgrade_critical(self):
        """Threat escalation should not downgrade critical."""
        assert calculate_severity(0.95, 0.5) == "critical"

    def test_low_threat_no_escalation(self):
        """Low threat should not cause escalation."""
        assert calculate_severity(0.1, 0.3) == "safe"


class TestCategoryDerivation:
    """Tests for category derivation."""

    def test_no_category_when_all_below_threshold(self):
        scores = {"threat": 0.1, "insult": 0.2, "obscene": 0.3,
                  "identity_attack": 0.1, "severe_toxicity": 0.0}
        assert derive_category(scores) == "none"

    def test_picks_highest_above_threshold(self):
        scores = {"threat": 0.3, "insult": 0.8, "obscene": 0.6,
                  "identity_attack": 0.1, "severe_toxicity": 0.0}
        assert derive_category(scores) == "insult"

    def test_threat_category(self):
        scores = {"threat": 0.9, "insult": 0.2, "obscene": 0.1,
                  "identity_attack": 0.1, "severe_toxicity": 0.0}
        assert derive_category(scores) == "threat"

    def test_exact_threshold_not_included(self):
        """Score of exactly 0.5 should not count (must exceed 0.5)."""
        scores = {"threat": 0.5, "insult": 0.5, "obscene": 0.5,
                  "identity_attack": 0.5, "severe_toxicity": 0.5}
        assert derive_category(scores) == "none"

    def test_just_above_threshold(self):
        scores = {"threat": 0.51, "insult": 0.1, "obscene": 0.1,
                  "identity_attack": 0.1, "severe_toxicity": 0.0}
        assert derive_category(scores) == "threat"


class TestLanguageDetection:
    """Tests for language detection."""

    def test_english_text(self):
        from app.services.language import detect_language
        assert detect_language("This is a great video!") == "english"

    def test_hindi_devanagari_text(self):
        from app.services.language import detect_language
        result = detect_language("यह बहुत अच्छा वीडियो है")
        assert result == "hindi"

    def test_hinglish_text(self):
        from app.services.language import detect_language
        result = detect_language("Yaar ye video toh amazing hai, loved the editing part")
        assert result == "hinglish"

    def test_empty_text_defaults_to_english(self):
        from app.services.language import detect_language
        assert detect_language("") == "english"
