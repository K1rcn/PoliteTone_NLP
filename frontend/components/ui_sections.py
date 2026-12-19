"""Modular high-contrast Streamlit UI sections for PoliteToneNLP."""

from __future__ import annotations

import html
import json
import re
from typing import Any

import streamlit as st

from frontend.components.backend_client import (
    AVAILABLE_MODELS,
    PROMPT_STRATEGIES,
    STRATEGY_DESCRIPTIONS,
    SUPPORTED_LANGUAGES,
    get_model_status,
)

SAMPLE_INPUTS = {
    "English": "You don't know anything, stop wasting my time with this nonsense!",
    "Urdu": "تمہیں اس موضوع کے بارے میں کچھ نہیں پتا، فضول بات مت کرو۔",
    "Roman Urdu": "Tumhein kuch samajh nahi aata, bakwas band karo!",
}


def _contains_urdu_script(text: str) -> bool:
    """Return True when text contains Arabic/Urdu script characters."""
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def render_header() -> None:
    """Render the high-contrast application hero banner."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">University NLP Research Project</div>
            <h1 class="hero-title">Prompt Engineering for Polite Tone Alteration</h1>
            <p class="hero-subtitle">
                Convert impolite or harsh social media text into polite, respectful language
                while preserving the original meaning and intent.
            </p>
            <div class="hero-langs">
                <span class="hero-lang-chip">English</span>
                <span class="hero-lang-chip">Urdu (اردو)</span>
                <span class="hero-lang-chip">Roman Urdu</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_configuration_controls() -> tuple[str, str, str]:
    """Render language, model, and prompt strategy selectors inside a clean white card."""
    with st.container(border=True):
        st.markdown('<div class="section-heading">1. Model & Prompt Configuration</div>', unsafe_allow_html=True)

        col_lang, col_model, col_strategy = st.columns(3, gap="medium")

        with col_lang:
            selected_language = st.selectbox(
                "Language",
                options=SUPPORTED_LANGUAGES,
                index=0,
                key="selected_language",
                help="Choose 'Automatic' to auto-detect English, Urdu, or Roman Urdu.",
            )

        with col_model:
            selected_model = st.selectbox(
                "Model",
                options=AVAILABLE_MODELS,
                index=0,
                key="selected_model",
                help="Select the pretrained model used to rewrite the sentence.",
            )

        with col_strategy:
            selected_strategy = st.selectbox(
                "Prompt Strategy",
                options=PROMPT_STRATEGIES,
                index=0,
                key="selected_strategy",
                help="Compare how different prompting strategies affect tone and meaning.",
            )

        st.markdown(
            f"""
            <div class="strategy-box">
                <strong>Strategy ({html.escape(selected_strategy)}):</strong>
                {html.escape(STRATEGY_DESCRIPTIONS[selected_strategy])}
            </div>
            """,
            unsafe_allow_html=True,
        )

        model_status = get_model_status(selected_model)
        if model_status["compatible"]:
            st.markdown(
                f"""
                <div class="status-box status-ready">
                    <strong>Model Ready — {html.escape(selected_model)}</strong>
                    ({html.escape(model_status['kind'])})<br>
                    {html.escape(model_status['reason'])} {html.escape(model_status['language_support_note'])}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class="status-box status-warn">
                    <strong>{html.escape(selected_model)} Unavailable:</strong>
                    {html.escape(model_status['reason'])}<br>
                    <small>{html.escape(model_status['memory_requirement'])}</small>
                </div>
                """,
                unsafe_allow_html=True,
            )

    return selected_language, selected_model, selected_strategy


def clear_input_callback() -> None:
    """Reset input text and output state cleanly via Streamlit callback."""
    st.session_state["input_text_area"] = ""
    st.session_state["generation_result"] = None
    st.session_state["generation_error"] = None


def fill_sample_callback(sample_text: str) -> None:
    """Populate the text input box with a sample sentence for quick testing."""
    st.session_state["input_text_area"] = sample_text
    st.session_state["generation_error"] = None


def render_input_section() -> tuple[str, bool]:
    """Render the text input card, quick sample buttons, and action buttons."""
    with st.container(border=True):
        st.markdown('<div class="section-heading">2. Enter Impolite Social Media Text</div>', unsafe_allow_html=True)

        s_col1, s_col2, s_col3, _ = st.columns([1.4, 1.4, 1.6, 2.6], gap="small")
        with s_col1:
            st.button(
                "Sample: English",
                type="secondary",
                use_container_width=True,
                on_click=fill_sample_callback,
                args=(SAMPLE_INPUTS["English"],),
            )
        with s_col2:
            st.button(
                "Sample: Urdu",
                type="secondary",
                use_container_width=True,
                on_click=fill_sample_callback,
                args=(SAMPLE_INPUTS["Urdu"],),
            )
        with s_col3:
            st.button(
                "Sample: Roman Urdu",
                type="secondary",
                use_container_width=True,
                on_click=fill_sample_callback,
                args=(SAMPLE_INPUTS["Roman Urdu"],),
            )

        user_text = st.text_area(
            label="Original impolite sentence",
            placeholder=(
                "Type or paste a rude/impolite social media comment in English, Urdu, or Roman Urdu...\n"
                "Example: You don't know anything, stop wasting my time!"
            ),
            height=135,
            key="input_text_area",
            label_visibility="collapsed",
        )

        btn_col1, btn_col2, _ = st.columns([2.2, 1.3, 3.5], gap="small")
        with btn_col1:
            generate_clicked = st.button(
                "Generate Polite Text",
                type="primary",
                use_container_width=True,
            )
        with btn_col2:
            st.button(
                "Clear Input",
                type="secondary",
                use_container_width=True,
                on_click=clear_input_callback,
            )

    return user_text, generate_clicked


def _render_copy_button(text_to_copy: str) -> None:
    """Render a client-side clipboard copy button styled to match the blue-white theme."""
    safe_json_text = json.dumps(text_to_copy)
    st.iframe(
        f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:2px 0; background:transparent;">
        <div style="display:flex; align-items:center; gap:12px; font-family: 'Segoe UI', sans-serif;">
            <button id="copy-btn" onclick="copyRewrittenText()" style="
                background-color: #ffffff;
                color: #1e3a8a;
                border: 2px solid #1d4ed8;
                border-radius: 10px;
                padding: 8px 18px;
                font-size: 14px;
                font-weight: 700;
                cursor: pointer;
                transition: all 0.15s ease;
            ">
                Copy Rewritten Text
            </button>
            <span id="copy-status" style="font-size: 13.5px; color: #1d4ed8; font-weight: 600;"></span>
        </div>
        <script>
            async function copyRewrittenText() {{
                const text = {safe_json_text};
                const statusEl = document.getElementById("copy-status");
                const btnEl = document.getElementById("copy-btn");
                try {{
                    await navigator.clipboard.writeText(text);
                    btnEl.style.backgroundColor = "#dbeafe";
                    statusEl.textContent = "Copied to clipboard!";
                    setTimeout(() => {{ statusEl.textContent = ""; }}, 2500);
                }} catch (err) {{
                    statusEl.style.color = "#b91c1c";
                    statusEl.textContent = "Clipboard blocked by browser. Use the copyable box below.";
                }}
            }}
        </script>
        </body>
        </html>
        """,
        height=54,
    )


def render_comparison_section(result: dict[str, Any] | None) -> None:
    """Display original and rewritten text side by side with copy support and crisp metrics."""
    if not result:
        return

    with st.container(border=True):
        st.markdown('<div class="section-heading">3. Tone Alteration Result</div>', unsafe_allow_html=True)

        st.markdown(
            f"""
            <div class="meta-row">
                <span class="meta-pill">Language: {html.escape(str(result.get("detected_language", "Unknown")))}</span>
                <span class="meta-pill">Model: {html.escape(str(result.get("model_name", "")))}</span>
                <span class="meta-pill">Strategy: {html.escape(str(result.get("prompt_strategy", "")))}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        original_text = str(result.get("original_text", ""))
        rewritten_text = str(result.get("rewritten_text", ""))

        original_rtl = "rtl-text" if _contains_urdu_script(original_text) else ""
        rewritten_rtl = "rtl-text" if _contains_urdu_script(rewritten_text) else ""

        left_col, right_col = st.columns(2, gap="medium")

        with left_col:
            st.markdown(
                f"""
                <div class="compare-card compare-card-original">
                    <div class="compare-label compare-label-original">Original Impolite Text</div>
                    <div class="compare-body {original_rtl}">{html.escape(original_text)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with right_col:
            st.markdown(
                f"""
                <div class="compare-card compare-card-polite">
                    <div class="compare-label compare-label-polite">Rewritten Polite Text</div>
                    <div class="compare-body {rewritten_rtl}">{html.escape(rewritten_text)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.write("")
        _render_copy_button(rewritten_text)

        with st.expander("Copyable Plain Text Fallback"):
            st.code(rewritten_text, language=None)

        evaluation = result.get("evaluation")
        if evaluation:
            with st.expander("Automated Evaluation Metrics (Heuristic Estimates)", expanded=True):
                m1, m2, m3, m4 = st.columns(4, gap="small")
                tiles = [
                    (m1, "Politeness", evaluation["politeness"]["score"]),
                    (m2, "Meaning Preservation", evaluation["meaning_preservation"]["score"]),
                    (m3, "Fluency", evaluation["fluency"]["score"]),
                    (m4, "Overall Score", evaluation["overall_score"]),
                ]
                for col, title, val in tiles:
                    with col:
                        st.markdown(
                            f"""
                            <div class="metric-tile">
                                <div class="metric-title">{html.escape(title)}</div>
                                <div class="metric-value">{val:.2f}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                st.markdown(
                    f"""
                    <div class="strategy-box" style="margin-top: 0.75rem;">
                        <strong>Limitations:</strong> {html.escape(evaluation["limitations"])}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
