"""Main Streamlit entry point for the PoliteToneNLP frontend.

Run from the project root (`d:\\PoliteToneNLP`):
    streamlit run frontend/app.py

This file handles UI orchestration only. Backend communication is delegated to
`frontend/components/backend_client.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Ensure project root is on sys.path when launched via `streamlit run frontend/app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.components.backend_client import generate_polite_text
from frontend.components.styles import apply_custom_styles
from frontend.components.ui_sections import (
    render_comparison_section,
    render_configuration_controls,
    render_header,
    render_input_section,
)


def _init_session_state() -> None:
    """Initialize Streamlit session state keys safely."""
    defaults = {
        "input_text_area": "",
        "generation_result": None,
        "generation_error": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def main() -> None:
    """Configure page layout and render the PoliteToneNLP interface."""
    st.set_page_config(
        page_title="PoliteToneNLP — Polite Tone Alteration",
        page_icon="💬",
        layout="wide",
    )

    apply_custom_styles()
    _init_session_state()

    render_header()

    selected_language, selected_model, selected_strategy = render_configuration_controls()
    st.write("")

    user_text, generate_clicked = render_input_section()

    if generate_clicked:
        st.session_state["generation_error"] = None
        if not user_text or not user_text.strip():
            st.session_state["generation_result"] = None
            st.session_state["generation_error"] = (
                "Please enter an impolite sentence before clicking 'Generate Polite Text'."
            )
        else:
            try:
                with st.spinner("Generating polite version..."):
                    result = generate_polite_text(
                        text=user_text,
                        language=selected_language,
                        model_name=selected_model,
                        prompt_strategy=selected_strategy,
                    )
                st.session_state["generation_result"] = result
            except (ValueError, RuntimeError) as exc:
                st.session_state["generation_result"] = None
                st.session_state["generation_error"] = str(exc)
            except Exception as exc:
                st.session_state["generation_result"] = None
                st.session_state["generation_error"] = (
                    f"Model generation failed: {exc}"
                )

    if st.session_state.get("generation_error"):
        st.error(st.session_state["generation_error"])

    if st.session_state.get("generation_result"):
        st.write("")
        render_comparison_section(st.session_state["generation_result"])


if __name__ == "__main__":
    main()
