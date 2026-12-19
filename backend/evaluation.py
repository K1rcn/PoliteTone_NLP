"""Evaluation metrics for politeness, meaning preservation, fluency, and overall quality.

IMPORTANT LIMITATIONS:
- Automated heuristics and lexical/n-gram metrics cannot fully capture pragmatic
  politeness, sarcasm, cultural honorifics, or semantic equivalence—especially for
  low-resource languages such as Urdu and Roman Urdu with non-standard spelling.
- Use these scores as consistent comparative indicators alongside human review.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

POLITE_MARKERS = {
    "English": {
        "please",
        "thank",
        "thanks",
        "appreciate",
        "kindly",
        "respectfully",
        "respectful",
        "could",
        "would",
        "suggest",
        "recommend",
        "understand",
        "perspective",
        "together",
        "prefer",
        "helpful",
        "excuse",
        "sorry",
        "perhaps",
        "might",
        "may",
        "seems",
        "appears",
        "familiar",
        "explore",
    },
    "Urdu": {
        "براہ",
        "کرم",
        "مہربانی",
        "شکریہ",
        "آپ",
        "جی",
        "گزارش",
        "محترم",
        "عزت",
        "خیال",
        "بہتر",
        "معذرت",
        "تعاون",
        "شاید",
        "گنجائش",
    },
    "Roman Urdu": {
        "meherbani",
        "barah",
        "karam",
        "shukriya",
        "aap",
        "ap",
        "ji",
        "guzarish",
        "izzat",
        "khayal",
        "behtar",
        "maazrat",
        "please",
        "mil",
        "samajh",
        "shayad",
    },
}

HARSH_MARKERS = {
    "English": {
        "stupid",
        "idiot",
        "useless",
        "shut",
        "trash",
        "garbage",
        "pathetic",
        "dumb",
        "nonsense",
        "hate",
        "worst",
        "waste",
        "fool",
        "loser",
        "rubbish",
        "hell",
    },
    "Urdu": {
        "بکواس",
        "بدتمیز",
        "بیوقوف",
        "بیکار",
        "فضول",
        "پاگل",
        "چپ",
        "غلط",
        "گھٹیا",
        "جاہل",
    },
    "Roman Urdu": {
        "bakwas",
        "badtameez",
        "bewaqoof",
        "bevakuf",
        "bekar",
        "fazool",
        "fuzool",
        "pagal",
        "chup",
        "ghalat",
        "galat",
        "ghatiya",
        "jahil",
        "kamina",
        "zaleel",
    },
}

STOPWORDS = {
    "a",
    "an",
    "the",
    "is",
    "are",
    "was",
    "were",
    "be",
    "to",
    "of",
    "and",
    "in",
    "that",
    "it",
    "for",
    "on",
    "with",
    "as",
    "this",
    "at",
    "by",
    "from",
    "ka",
    "ki",
    "ke",
    "ko",
    "se",
    "hai",
    "hain",
    "کا",
    "کی",
    "کے",
    "کو",
    "سے",
    "ہے",
    "ہیں",
}

PROMPT_LEAKAGE_PATTERNS = (
    r"\bsentence\s*:",
    r"\binput\s*:",
    r"\boutput\s*:",
    r"\bexamples\s*:",
    r"\brewrite the following\b",
)


def _tokenize(text: str) -> list[str]:
    """Extract lowercase word tokens across Latin and Urdu/Arabic scripts."""
    return re.findall(r"[\w\u0600-\u06FF]+", (text or "").lower())


def _char_ngrams(text: str, n: int = 3) -> Counter[str]:
    """Build character n-gram frequency counter (robust to Roman Urdu spelling variance)."""
    normalized = re.sub(r"\s+", " ", (text or "").lower().strip())
    if len(normalized) < n:
        return Counter([normalized]) if normalized else Counter()
    return Counter(normalized[i : i + n] for i in range(len(normalized) - n + 1))


def _cosine_counter_similarity(c1: Counter[str], c2: Counter[str]) -> float:
    """Compute cosine similarity between two Counter vectors."""
    if not c1 or not c2:
        return 0.0
    common = set(c1) & set(c2)
    dot = sum(c1[k] * c2[k] for k in common)
    norm1 = math.sqrt(sum(v * v for v in c1.values()))
    norm2 = math.sqrt(sum(v * v for v in c2.values()))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


def _has_urdu_script(text: str) -> bool:
    """Return True if text contains Urdu/Arabic Unicode characters."""
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def evaluate_politeness(original_text: str, rewritten_text: str, language: str = "English") -> dict[str, Any]:
    """Estimate politeness improvement using polite-marker presence and harsh-word reduction."""
    if not rewritten_text or not rewritten_text.strip():
        return {
            "score": 0.0,
            "polite_markers_count": 0,
            "harsh_original_count": 0,
            "harsh_remaining_count": 0,
            "unchanged_copy": False,
        }

    unchanged_copy = rewritten_text.strip().lower() == (original_text or "").strip().lower()
    if unchanged_copy:
        return {
            "score": 0.1,
            "polite_markers_count": 0,
            "harsh_original_count": 0,
            "harsh_remaining_count": 0,
            "unchanged_copy": True,
        }

    if language == "Urdu" and not _has_urdu_script(rewritten_text):
        return {
            "score": 0.1,
            "polite_markers_count": 0,
            "harsh_original_count": 0,
            "harsh_remaining_count": 0,
            "unchanged_copy": False,
        }

    orig_tokens = _tokenize(original_text)
    rew_tokens = _tokenize(rewritten_text)

    polite_vocab = POLITE_MARKERS.get(language, set().union(*POLITE_MARKERS.values()))
    harsh_vocab = HARSH_MARKERS.get(language, set().union(*HARSH_MARKERS.values()))

    polite_hits = sum(1 for t in rew_tokens if t in polite_vocab)
    harsh_orig = sum(1 for t in orig_tokens if t in harsh_vocab)
    harsh_rew = sum(1 for t in rew_tokens if t in harsh_vocab)

    # Base score rewards polite markers and absence/reduction of harsh markers
    polite_component = min(1.0, polite_hits / 2.0) * 0.55
    if harsh_orig > 0:
        reduction_ratio = max(0.0, (harsh_orig - harsh_rew) / harsh_orig)
        de_escalation_component = reduction_ratio * 0.45
    else:
        de_escalation_component = 0.45 if harsh_rew == 0 else max(0.0, 0.45 - 0.2 * harsh_rew)

    score = round(min(1.0, max(0.0, polite_component + de_escalation_component)), 4)
    return {
        "score": score,
        "polite_markers_count": polite_hits,
        "harsh_original_count": harsh_orig,
        "harsh_remaining_count": harsh_rew,
        "unchanged_copy": False,
    }


def evaluate_meaning_preservation(original_text: str, rewritten_text: str) -> dict[str, Any]:
    """Estimate meaning preservation via content-token overlap and character 3-gram similarity."""
    if not original_text.strip() or not rewritten_text.strip():
        return {"score": 0.0, "content_jaccard": 0.0, "char_3gram_cosine": 0.0}

    orig_content = {t for t in _tokenize(original_text) if t not in STOPWORDS}
    rew_content = {t for t in _tokenize(rewritten_text) if t not in STOPWORDS}

    if orig_content or rew_content:
        content_jaccard = len(orig_content & rew_content) / len(orig_content | rew_content)
    else:
        content_jaccard = 0.0

    char_cos = _cosine_counter_similarity(_char_ngrams(original_text, 3), _char_ngrams(rewritten_text, 3))

    # Character n-grams are weighted higher because polite paraphrasing replaces rude words
    score = round(min(1.0, max(0.0, 0.35 * content_jaccard + 0.65 * char_cos)), 4)
    return {
        "score": score,
        "content_jaccard": round(content_jaccard, 4),
        "char_3gram_cosine": round(char_cos, 4),
    }


def evaluate_fluency(original_text: str, rewritten_text: str, language: str = "English") -> dict[str, Any]:
    """Estimate surface fluency via length balance, prompt-leakage checks, script match, and repetition rate."""
    text = (rewritten_text or "").strip()
    if not text:
        return {"score": 0.0, "prompt_leakage": False, "language_mismatch": False, "repetition_ratio": 1.0, "length_ratio": 0.0}

    orig_len = max(1, len(_tokenize(original_text)))
    rew_tokens = _tokenize(text)
    rew_len = len(rew_tokens)

    if rew_len == 0:
        return {"score": 0.0, "prompt_leakage": False, "language_mismatch": False, "repetition_ratio": 1.0, "length_ratio": 0.0}

    # Check prompt leakage and Urdu script mismatch
    has_leakage = any(re.search(pat, text, flags=re.IGNORECASE) for pat in PROMPT_LEAKAGE_PATTERNS)
    language_mismatch = language == "Urdu" and not _has_urdu_script(text)

    # Check consecutive/global repetition (unique token ratio)
    unique_ratio = len(set(rew_tokens)) / rew_len
    repetition_penalty = 0.0 if unique_ratio >= 0.6 else (0.6 - unique_ratio)

    # Reasonable expansion for polite phrasing: 0.7x to 3.0x of original tokens
    length_ratio = rew_len / orig_len
    if 0.7 <= length_ratio <= 3.0:
        length_score = 1.0
    elif length_ratio < 0.7:
        length_score = max(0.2, length_ratio / 0.7)
    else:
        length_score = max(0.2, 3.0 / length_ratio)

    punctuation_ok = 1.0 if text[-1] in ".!?۔" else 0.85

    score = 0.45 * length_score + 0.35 * min(1.0, unique_ratio / 0.75) + 0.20 * punctuation_ok
    score -= repetition_penalty * 0.5
    if has_leakage:
        score -= 0.4
    if language_mismatch:
        score -= 0.6

    return {
        "score": round(min(1.0, max(0.0, score)), 4),
        "prompt_leakage": has_leakage,
        "language_mismatch": language_mismatch,
        "unique_token_ratio": round(unique_ratio, 4),
        "length_ratio": round(length_ratio, 4),
    }


def evaluate_rewrite(
    original_text: str,
    rewritten_text: str,
    language: str = "English",
) -> dict[str, Any]:
    """Compute Politeness, Meaning Preservation, Fluency, and Overall scores with limitations."""
    politeness = evaluate_politeness(original_text, rewritten_text, language=language)
    meaning = evaluate_meaning_preservation(original_text, rewritten_text)
    fluency = evaluate_fluency(original_text, rewritten_text, language=language)

    overall = round(
        0.40 * politeness["score"] + 0.35 * meaning["score"] + 0.25 * fluency["score"],
        4,
    )

    return {
        "politeness": politeness,
        "meaning_preservation": meaning,
        "fluency": fluency,
        "overall_score": overall,
        "limitations": (
            "Heuristic lexical and n-gram metrics approximate surface politeness, word retention, "
            "and fluency, but cannot fully verify semantic equivalence, sarcasm, or Urdu/Roman Urdu "
            "pragmatics. Human evaluation is recommended for final research conclusions."
        ),
    }
