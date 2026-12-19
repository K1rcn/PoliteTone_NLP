"""Text cleaning and language detection for English, Urdu, and Roman Urdu."""

from __future__ import annotations

import re
from langdetect import LangDetectException, detect

SUPPORTED_EXPLICIT_LANGUAGES = {"English", "Urdu", "Roman Urdu"}

# Unambiguous or high-confidence Roman Urdu vocabulary (lowercase tokens)
STRONG_ROMAN_URDU_WORDS = {
    "tum",
    "tumhein",
    "tumhara",
    "tumhari",
    "tumhare",
    "aap",
    "apko",
    "aapko",
    "aapka",
    "aapki",
    "karo",
    "karna",
    "karti",
    "karte",
    "kya",
    "kyun",
    "kyu",
    "nahi",
    "nhi",
    "nahe",
    "hai",
    "hain",
    "hoon",
    "hun",
    "mera",
    "meri",
    "mere",
    "tera",
    "teri",
    "tere",
    "ghalat",
    "galat",
    "bakwas",
    "fazool",
    "fuzool",
    "bewaqoof",
    "bevakuf",
    "samajh",
    "samjho",
    "samajhte",
    "bohot",
    "bahut",
    "achha",
    "acha",
    "bura",
    "chup",
    "yaar",
    "yar",
    "bhai",
    "kuch",
    "kuchh",
    "lekin",
    "magar",
    "abhi",
    "phir",
    "baat",
    "kaam",
    "waqt",
    "zyada",
    "ziyada",
    "bilkul",
    "pagal",
    "tameez",
    "badtameez",
    "sharam",
    "faltu",
    "jao",
    "aao",
    "dekho",
    "suno",
    "bolo",
    "chahiye",
    "raha",
    "rahi",
    "rahe",
    "gaya",
    "gayi",
    "gaye",
    "meherbani",
    "shukriya",
}

# Context-dependent cues that only trigger Roman Urdu when combined with another cue
WEAK_ROMAN_URDU_WORDS = {
    "ho",
    "ka",
    "ki",
    "ke",
    "ko",
    "se",
    "pe",
    "mein",
    "main",
    "na",
    "ye",
    "yeh",
    "woh",
    "aur",
    "agar",
    "toh",
    "bhi",
    "sab",
    "koi",
    "mat",
    "par",
    "ap",
    "kr",
}

LANGDETECT_MAP = {
    "en": "English",
    "ur": "Urdu",
}


def clean_text(text: str) -> str:
    """Clean social media noise (URLs, @mentions, extra whitespace) while preserving meaning."""
    if text is None:
        return ""

    cleaned = str(text)
    # Remove URLs
    cleaned = re.sub(r"https?://\S+|www\.\S+", " ", cleaned)
    # Remove @mentions
    cleaned = re.sub(r"@\w+", " ", cleaned)
    # Keep hashtag word content without the '#' symbol
    cleaned = re.sub(r"#(\w+)", r"\1", cleaned)
    # Collapse repeated whitespace
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def detect_language(text: str) -> str:
    """Detect whether text is English, Urdu (Arabic script), or Roman Urdu."""
    if not text or not text.strip():
        return "Unknown"

    # 1. Urdu script detection (Arabic/Urdu Unicode block)
    if re.search(r"[\u0600-\u06FF]", text):
        return "Urdu"

    # 2. Roman Urdu lexicon detection on alphabetic tokens
    tokens = re.findall(r"[a-zA-Z]+", text.lower())
    if tokens:
        strong_hits = sum(1 for token in tokens if token in STRONG_ROMAN_URDU_WORDS)
        weak_hits = sum(1 for token in tokens if token in WEAK_ROMAN_URDU_WORDS)
        if strong_hits >= 1 or weak_hits >= 2:
            return "Roman Urdu"

    # 3. Fallback statistical detection via langdetect
    try:
        code = detect(text)
        return LANGDETECT_MAP.get(code, code)
    except LangDetectException:
        return "Unknown"


def preprocess_text(text: str, selected_language: str = "Automatic") -> tuple[str, str]:
    """Clean input text and determine its language (automatic or explicit override)."""
    cleaned = clean_text(text)

    if selected_language in SUPPORTED_EXPLICIT_LANGUAGES:
        language = selected_language
    else:
        language = detect_language(cleaned)

    return cleaned, language
