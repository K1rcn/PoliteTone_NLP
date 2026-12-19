"""Frontend-to-backend communication adapter for PoliteToneNLP.

Routes requests from the Streamlit UI (`frontend/app.py`) to the independent
`backend/` modules. Never exposes API keys or runs model inference directly in
the UI layer.
"""

from __future__ import annotations

from typing import Any

from backend.evaluation import evaluate_rewrite
from backend.model import rewrite_to_polite
from backend.model_loader import MODEL_REGISTRY, check_model_compatibility

SUPPORTED_LANGUAGES = [
    "Automatic",
    "English",
    "Urdu",
    "Roman Urdu",
]

AVAILABLE_MODELS = list(MODEL_REGISTRY.keys())

PROMPT_STRATEGIES = [
    "Zero-shot",
    "Few-shot",
    "Role-based",
    "Structured prompting",
]

STRATEGY_DESCRIPTIONS = {
    "Zero-shot": "Direct instruction asking the model to rewrite politely without examples.",
    "Few-shot": "Includes language-specific input-output examples to guide tone alteration.",
    "Role-based": "Assigns a respectful communication specialist persona before rewriting.",
    "Structured prompting": "Provides numbered step-by-step constraints for tone and intent preservation.",
}


def get_model_status(model_name: str) -> dict[str, Any]:
    """Return compatibility status, memory requirements, and language-support notes."""
    compat = check_model_compatibility(model_name)
    spec = MODEL_REGISTRY[model_name]
    return {
        "model_name": model_name,
        "kind": spec["kind"],
        "compatible": compat["compatible"],
        "reason": compat["reason"],
        "memory_requirement": compat["memory_requirement"],
        "language_support_note": spec["language_support_note"],
    }


def generate_polite_text(
    text: str,
    language: str,
    model_name: str,
    prompt_strategy: str,
) -> dict[str, Any]:
    """Run real backend preprocessing, prompt construction, inference, and evaluation."""
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty. Please enter a sentence to rewrite.")

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language selection: {language}")

    if model_name not in AVAILABLE_MODELS:
        raise ValueError(f"Unsupported model selection: {model_name}")

    if prompt_strategy not in PROMPT_STRATEGIES:
        raise ValueError(f"Unsupported prompt strategy: {prompt_strategy}")

    generation = rewrite_to_polite(
        text=text,
        model_name=model_name,
        prompt_strategy=prompt_strategy,
        language=language,
    )
    evaluation = evaluate_rewrite(
        original_text=generation["original_text"],
        rewritten_text=generation["rewritten_text"],
        language=generation["detected_language"],
    )
    generation["evaluation"] = evaluation
    return generation
