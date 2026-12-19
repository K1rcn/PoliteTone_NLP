"""Unified text-generation interface connecting preprocessing, prompts, and models."""

from __future__ import annotations

import re
import time
from typing import Any

from backend.model_loader import load_model
from backend.preprocessing import preprocess_text
from backend.prompts import build_prompt, normalize_strategy_name


def _clean_generated_text(raw_text: str) -> str:
    """Remove common prompt prefixes or wrapping quotes from model output."""
    text = (raw_text or "").strip()
    text = re.sub(r"^(?:output|rewritten sentence|polite version|polite sentence)\s*:\s*", "", text, flags=re.IGNORECASE)
    if len(text) >= 2 and ((text[0] == '"' and text[-1] == '"') or (text[0] == "'" and text[-1] == "'")):
        text = text[1:-1].strip()
    return text.strip()


def generate_response(
    prompt: str,
    model_name: str = "Gemini 3.5 Flash-Lite",
    max_new_tokens: int = 128,
) -> str:
    """Run inference on the selected model for a fully constructed prompt."""
    bundle = load_model(model_name)
    backend = bundle["backend"]

    if backend == "gemini":
        client = bundle["client"]
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=bundle["model_id"],
                    contents=prompt,
                )
                text = getattr(response, "text", None)
                if not text:
                    raise RuntimeError(f"Model '{model_name}' returned an empty response.")
                return _clean_generated_text(text)
            except Exception as exc:
                last_error = exc
                err_str = str(exc)
                if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                    raise RuntimeError(
                        "Gemini API free-tier rate limit reached (15 requests/minute). "
                        "Please wait ~30 seconds and try again."
                    ) from exc
                if attempt < 2:
                    time.sleep(1.0 * (attempt + 1))
        raise RuntimeError(f"Gemini API request failed after retries: {last_error}") from last_error

    import torch  # noqa: WPS433

    tokenizer = bundle["tokenizer"]
    model = bundle["model"]

    if backend == "huggingface_seq2seq":
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512).to(bundle["device"])
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                num_beams=4,
                early_stopping=True,
                no_repeat_ngram_size=3,
            )
        decoded = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return _clean_generated_text(decoded)

    if backend == "huggingface_causal":
        messages = [{"role": "user", "content": prompt}]
        if hasattr(tokenizer, "apply_chat_template"):
            formatted_prompt = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )
        else:
            formatted_prompt = prompt

        inputs = tokenizer(formatted_prompt, return_tensors="pt", truncation=True, max_length=1024).to(model.device)
        prompt_len = inputs["input_ids"].shape[1]
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        generated_tokens = outputs[0][prompt_len:]
        decoded = tokenizer.decode(generated_tokens, skip_special_tokens=True)
        return _clean_generated_text(decoded)

    raise ValueError(f"Unsupported backend '{backend}' for model '{model_name}'.")


def rewrite_to_polite(
    text: str,
    model_name: str = "Gemini 3.5 Flash-Lite",
    prompt_strategy: str = "Zero-shot",
    language: str = "Automatic",
) -> dict[str, Any]:
    """End-to-end backend function: preprocess text, build prompt, and generate polite output."""
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    canonical_strategy = normalize_strategy_name(prompt_strategy)
    cleaned_text, detected_language = preprocess_text(text, selected_language=language)
    if not cleaned_text:
        raise ValueError("Input contains no usable text after removing URLs and mentions.")

    prompt = build_prompt(
        text=cleaned_text,
        strategy=canonical_strategy,
        language=detected_language,
    )
    rewritten_text = generate_response(prompt=prompt, model_name=model_name)

    return {
        "original_text": text.strip(),
        "cleaned_text": cleaned_text,
        "rewritten_text": rewritten_text,
        "detected_language": detected_language,
        "model_name": model_name,
        "prompt_strategy": canonical_strategy,
        "prompt_used": prompt,
        "is_mock": False,
    }
