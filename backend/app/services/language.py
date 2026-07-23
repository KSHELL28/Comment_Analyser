"""Language detection service.

Detects whether text is English, Hindi, or Hinglish (code-mixed).
Uses langdetect for base detection and a heuristic for Hinglish.
"""

import logging
import re
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

logger = logging.getLogger(__name__)

# Set seed for deterministic results
DetectorFactory.seed = 0

# Common Hindi words written in Latin script (for Hinglish detection)
HINDI_LATIN_WORDS = {
    "hai", "hain", "ka", "ki", "ke", "ko", "se", "me", "mein",
    "nahi", "nahin", "kya", "kaise", "kyun", "kab", "kahan",
    "acha", "accha", "bahut", "bohot", "bhai", "yaar", "dost",
    "bhi", "toh", "par", "lekin", "aur", "ya", "agar",
    "abhi", "woh", "yeh", "ye", "wo", "tu", "tum", "aap",
    "mera", "meri", "tera", "teri", "uska", "uski",
    "karo", "karna", "karke", "dekho", "dekhna", "bolo", "bolna",
    "chalo", "chal", "jao", "jana", "aao", "aana",
    "achha", "theek", "sahi", "galat", "pyaar", "dil",
    "pagal", "bakwas", "mazaa", "maza", "maja",
    "arre", "arrey", "haha", "lol", "ji", "sahab",
    "bilkul", "ekdum", "bohut", "zyada", "kam",
    "samajh", "pata", "matlab", "fir", "phir",
    "suno", "dekh", "bol", "chal", "ruk", "baat",
    "wala", "wali", "vale", "waala", "waali",
    "kuch", "sab", "log", "banda", "bande",
}

# Minimum word count threshold for reliable detection
MIN_WORDS_FOR_DETECTION = 2


def detect_language(text: str) -> str:
    """Detect whether text is English, Hindi, or Hinglish.

    Args:
        text: The comment text to analyze.

    Returns:
        One of: 'english', 'hindi', 'hinglish'
    """
    if not text or not text.strip():
        return "english"  # Default for empty text

    cleaned = text.strip()

    # Check for Devanagari script (Hindi)
    devanagari_chars = len(re.findall(r'[\u0900-\u097F]', cleaned))
    alpha_chars = len(re.findall(r'[a-zA-Z]', cleaned))
    total_meaningful = devanagari_chars + alpha_chars

    if total_meaningful == 0:
        return "english"  # Emojis only, default

    # If significant Devanagari presence
    if devanagari_chars > 0:
        devanagari_ratio = devanagari_chars / total_meaningful
        if devanagari_ratio > 0.5:
            return "hindi"
        elif alpha_chars > 0:
            return "hinglish"  # Mix of Devanagari + Latin

    # Try langdetect for base detection
    try:
        detected = detect(cleaned)
    except LangDetectException:
        return "english"  # Default on failure

    if detected == "hi":
        return "hindi"

    # Check for Hinglish: Latin-script text with Hindi words
    words = re.findall(r'[a-zA-Z]+', cleaned.lower())
    if len(words) >= MIN_WORDS_FOR_DETECTION:
        hindi_word_count = sum(1 for w in words if w in HINDI_LATIN_WORDS)
        hindi_ratio = hindi_word_count / len(words)

        if hindi_ratio >= 0.2:  # At least 20% Hindi words
            return "hinglish"

    return "english"
