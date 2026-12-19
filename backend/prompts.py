"""Prompt engineering strategies for polite tone alteration across languages."""

from __future__ import annotations

STRATEGY_ALIASES = {
    "zero-shot": "Zero-shot",
    "zero shot": "Zero-shot",
    "few-shot": "Few-shot",
    "few shot": "Few-shot",
    "role-based": "Role-based",
    "role based": "Role-based",
    "structured": "Structured prompting",
    "structured prompting": "Structured prompting",
}

LANGUAGE_INSTRUCTIONS = {
    "English": "Write the rewritten sentence in clear, natural, polite English.",
    "Urdu": (
        "Write the rewritten sentence in natural, polite Urdu using Urdu script (اردو). "
        "Do not translate into English or Roman Urdu."
    ),
    "Roman Urdu": (
        "Write the rewritten sentence in natural, polite Roman Urdu using Latin letters "
        "(for example: 'Aap', 'Meherbani farma kar', 'Barah-e-karam'). "
        "Do not switch to Urdu script or pure English."
    ),
}

FEW_SHOT_EXAMPLES = {
    "English": (
        "Input: You don't know anything.\n"
        "Output: I think there are some important points we could look at together.\n\n"
        "Input: Stop wasting my time with this nonsense.\n"
        "Output: I would appreciate it if we could focus on the key issue."
    ),
    "Urdu": (
        "Input: تمہیں کچھ سمجھ نہیں آتا۔\n"
        "Output: میرا خیال ہے کہ اگر ہم اس بات کو ایک بار پھر دیکھ لیں تو بہتر ہوگا۔\n\n"
        "Input: فضول باتیں کر کے میرا وقت ضائع مت کرو۔\n"
        "Output: براہِ کرم ہم اصل موضوع پر توجہ دیں تاکہ وقت کی بچت ہو سکے۔"
    ),
    "Roman Urdu": (
        "Input: Tumhein kuch samajh nahi aata.\n"
        "Output: Mera khayal hai agar hum is baat ko mil kar samajh lein to behtar hoga.\n\n"
        "Input: Fazool baatein kar ke mera waqt zaya mat karo.\n"
        "Output: Barah-e-karam asal mauzoo par baat karein taa ke hamara waqt bach sake."
    ),
}


def _language_rule(language: str) -> str:
    """Return explicit language preservation guidance for the prompt."""
    return LANGUAGE_INSTRUCTIONS.get(
        language,
        "Keep the rewritten sentence in the exact same language and script as the original sentence.",
    )


def normalize_strategy_name(strategy: str) -> str:
    """Normalize strategy names to canonical labels."""
    key = (strategy or "").strip().lower()
    if key not in STRATEGY_ALIASES:
        raise ValueError(
            f"Unsupported prompt strategy '{strategy}'. "
            "Choose from: Zero-shot, Few-shot, Role-based, Structured prompting."
        )
    return STRATEGY_ALIASES[key]


def zero_shot_prompt(text: str, language: str = "English") -> str:
    """Build a direct zero-shot prompt without examples."""
    return (
        "Rewrite the following sentence in a polite and respectful tone.\n"
        "Preserve its original meaning without turning disagreement into agreement.\n"
        f"{_language_rule(language)}\n"
        "Return only the rewritten sentence.\n\n"
        f"Sentence: {text}"
    )


def few_shot_prompt(text: str, language: str = "English") -> str:
    """Build a few-shot prompt with language-appropriate input-output examples."""
    examples = FEW_SHOT_EXAMPLES.get(language, FEW_SHOT_EXAMPLES["English"])
    return (
        "Rewrite the sentence politely while preserving its original meaning.\n"
        f"{_language_rule(language)}\n"
        "Return only the final rewritten sentence.\n\n"
        f"Examples:\n{examples}\n\n"
        f"Now rewrite:\nInput: {text}\nOutput:"
    )


def role_based_prompt(text: str, language: str = "English") -> str:
    """Build a role-based prompt assigning a respectful communication persona."""
    return (
        "You are a professional, empathetic communication specialist who helps people "
        "express honest opinions respectfully on social media.\n"
        "Rewrite the following sentence in a polite, respectful, and constructive tone "
        "without changing its core message or intent.\n"
        f"{_language_rule(language)}\n"
        "Return only the polite sentence.\n\n"
        f"Sentence: {text}"
    )


def structured_prompt(text: str, language: str = "English") -> str:
    """Build a step-by-step structured prompt with explicit constraints."""
    return (
        "Transform the following sentence using these exact steps:\n"
        "1. Identify rude, harsh, or disrespectful wording.\n"
        "2. Preserve the original core message, intent, and stance (do not turn disagreement into agreement).\n"
        "3. Replace harsh wording with respectful and polite phrasing.\n"
        f"4. {_language_rule(language)}\n"
        "5. Keep the sentence natural, concise, and clear.\n\n"
        "Return only the final rewritten sentence with no explanations.\n\n"
        f"Sentence: {text}"
    )


def build_prompt(text: str, strategy: str, language: str = "English") -> str:
    """Dispatch prompt construction for the requested strategy and language."""
    canonical = normalize_strategy_name(strategy)
    builders = {
        "Zero-shot": zero_shot_prompt,
        "Few-shot": few_shot_prompt,
        "Role-based": role_based_prompt,
        "Structured prompting": structured_prompt,
    }
    return builders[canonical](text=text, language=language)
