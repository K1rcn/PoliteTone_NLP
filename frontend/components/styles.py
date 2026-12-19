"""Custom high-contrast blue-and-white CSS styling for the PoliteToneNLP frontend."""

import streamlit as st


def apply_custom_styles() -> None:
    """Inject a crisp, accessible blue-and-white theme with high-contrast text."""
    st.markdown(
        """
        <style>
            /* Global canvas & guaranteed high-contrast dark text */
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stHeader"] {
                background-color: #f1f6fd !important;
                color: #0f172a !important;
            }

            .main .block-container {
                max-width: 1140px;
                padding-top: 1.75rem;
                padding-bottom: 3rem;
            }

            /* Force crisp readable text on all standard Streamlit elements */
            .stMarkdown,
            .stMarkdown p,
            .stMarkdown li,
            .stMarkdown span,
            label,
            [data-testid="stWidgetLabel"] p,
            [data-testid="stCaptionContainer"],
            [data-testid="stCaptionContainer"] p {
                color: #0f172a !important;
            }

            [data-testid="stWidgetLabel"] p {
                font-size: 0.95rem !important;
                font-weight: 700 !important;
                color: #1e3a8a !important;
            }

            /* Hero header card */
            .hero-card {
                background: linear-gradient(135deg, #1e3a8a 0%, #1d4ed8 52%, #0284c7 100%);
                color: #ffffff !important;
                padding: 1.85rem 2.1rem;
                border-radius: 18px;
                box-shadow: 0 12px 28px rgba(29, 78, 216, 0.18);
                margin-bottom: 1.35rem;
                border: 1px solid rgba(255, 255, 255, 0.16);
            }

            .hero-badge {
                display: inline-block;
                background-color: rgba(255, 255, 255, 0.22);
                color: #ffffff !important;
                font-size: 0.78rem;
                font-weight: 700;
                letter-spacing: 0.05em;
                text-transform: uppercase;
                padding: 0.3rem 0.85rem;
                border-radius: 999px;
                margin-bottom: 0.75rem;
            }

            .hero-title {
                margin: 0 0 0.5rem 0;
                font-size: 1.85rem;
                font-weight: 800;
                line-height: 1.25;
                color: #ffffff !important;
            }

            .hero-subtitle {
                margin: 0 0 0.9rem 0;
                font-size: 1.02rem;
                line-height: 1.55;
                color: #eff6ff !important;
            }

            .hero-langs {
                display: flex;
                flex-wrap: wrap;
                gap: 0.5rem;
            }

            .hero-lang-chip {
                background-color: #ffffff;
                color: #1e3a8a !important;
                font-size: 0.82rem;
                font-weight: 700;
                padding: 0.24rem 0.75rem;
                border-radius: 999px;
            }

            /* Section headings & white container cards */
            .section-heading {
                color: #1e3a8a !important;
                font-size: 1.1rem;
                font-weight: 800;
                margin-bottom: 0.65rem;
                letter-spacing: -0.01em;
            }

            [data-testid="stVerticalBlockBorderWrapper"] {
                background-color: #ffffff !important;
                border: 1px solid #bfdbfe !important;
                border-radius: 16px !important;
                box-shadow: 0 6px 18px rgba(30, 58, 138, 0.06) !important;
                padding: 0.35rem 0.5rem !important;
            }

            /* Selectbox & Textarea crisp white surfaces + dark text */
            [data-baseweb="select"] > div,
            [data-baseweb="textarea"] > div,
            textarea {
                background-color: #ffffff !important;
                color: #0f172a !important;
                border: 1.5px solid #93c5fd !important;
                border-radius: 10px !important;
            }

            [data-baseweb="select"] span,
            [data-baseweb="select"] input,
            [data-baseweb="popover"] li,
            [data-baseweb="menu"] li {
                color: #0f172a !important;
                background-color: #ffffff !important;
                font-weight: 500 !important;
            }

            [data-baseweb="menu"] li:hover {
                background-color: #eff6ff !important;
                color: #1d4ed8 !important;
            }

            textarea {
                font-size: 1.03rem !important;
                line-height: 1.6 !important;
                padding: 0.85rem 1rem !important;
            }

            textarea::placeholder {
                color: #64748b !important;
                opacity: 1 !important;
            }

            /* Strategy & Model status callout boxes */
            .strategy-box {
                background-color: #f8fbff;
                border: 1px solid #dbeafe;
                border-left: 4px solid #2563eb;
                border-radius: 10px;
                padding: 0.7rem 0.95rem;
                color: #0f172a !important;
                font-size: 0.93rem;
                line-height: 1.5;
                margin-top: 0.35rem;
                margin-bottom: 0.65rem;
            }

            .status-box {
                border-radius: 10px;
                padding: 0.75rem 1rem;
                font-size: 0.92rem;
                line-height: 1.5;
                color: #0f172a !important;
            }

            .status-ready {
                background-color: #eff6ff;
                border: 1px solid #93c5fd;
                border-left: 4px solid #1d4ed8;
            }

            .status-warn {
                background-color: #fffbeb;
                border: 1px solid #fcd34d;
                border-left: 4px solid #d97706;
            }

            /* Side-by-side comparison cards */
            .compare-card {
                background-color: #ffffff;
                border: 1.5px solid #bfdbfe;
                border-radius: 14px;
                padding: 1.25rem 1.35rem;
                min-height: 185px;
                box-shadow: 0 6px 16px rgba(37, 99, 235, 0.08);
            }

            .compare-card-original {
                border-top: 5px solid #475569;
                background-color: #ffffff;
            }

            .compare-card-polite {
                border-top: 5px solid #1d4ed8;
                background-color: #f8fbff;
            }

            .compare-label {
                font-size: 0.85rem;
                font-weight: 800;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                margin-bottom: 0.7rem;
            }

            .compare-label-original {
                color: #334155 !important;
            }

            .compare-label-polite {
                color: #1d4ed8 !important;
            }

            .compare-body {
                font-size: 1.08rem;
                line-height: 1.7;
                color: #0f172a !important;
                font-weight: 500;
                white-space: pre-wrap;
                word-wrap: break-word;
            }

            .rtl-text {
                direction: rtl;
                text-align: right;
                font-size: 1.2rem;
                line-height: 2.0;
                font-family: "Noto Nastaliq Urdu", "Jameel Noori Nastaleeq", "Segoe UI", Tahoma, sans-serif;
            }

            /* Metadata pills */
            .meta-row {
                display: flex;
                flex-wrap: wrap;
                gap: 0.55rem;
                margin-bottom: 1rem;
            }

            .meta-pill {
                background-color: #dbeafe;
                color: #1e3a8a !important;
                border: 1px solid #93c5fd;
                border-radius: 999px;
                padding: 0.3rem 0.85rem;
                font-size: 0.85rem;
                font-weight: 700;
            }

            /* Evaluation metric tiles */
            .metric-tile {
                background-color: #f8fbff;
                border: 1px solid #bfdbfe;
                border-radius: 12px;
                padding: 0.85rem 1rem;
                text-align: center;
            }

            .metric-title {
                font-size: 0.82rem;
                font-weight: 700;
                color: #1e3a8a !important;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                margin-bottom: 0.25rem;
            }

            .metric-value {
                font-size: 1.55rem;
                font-weight: 800;
                color: #0f172a !important;
            }

            /* Buttons */
            .stButton > button[kind="primary"] {
                background-color: #1d4ed8 !important;
                border: 1px solid #1e40af !important;
                color: #ffffff !important;
                font-weight: 700 !important;
                font-size: 0.96rem !important;
                border-radius: 10px !important;
                padding: 0.6rem 1.15rem !important;
            }

            .stButton > button[kind="primary"] p {
                color: #ffffff !important;
            }

            .stButton > button[kind="primary"]:hover {
                background-color: #1e40af !important;
            }

            .stButton > button[kind="secondary"] {
                background-color: #ffffff !important;
                border: 1.5px solid #60a5fa !important;
                color: #1e3a8a !important;
                font-weight: 700 !important;
                font-size: 0.94rem !important;
                border-radius: 10px !important;
                padding: 0.55rem 1rem !important;
            }

            .stButton > button[kind="secondary"] p {
                color: #1e3a8a !important;
            }

            .stButton > button[kind="secondary"]:hover {
                background-color: #eff6ff !important;
                border-color: #1d4ed8 !important;
            }

            /* Expanders & alerts high-contrast */
            [data-testid="stExpander"] {
                background-color: #ffffff !important;
                border: 1px solid #bfdbfe !important;
                border-radius: 12px !important;
            }

            [data-testid="stExpander"] summary,
            [data-testid="stExpander"] summary p {
                color: #1e3a8a !important;
                font-weight: 700 !important;
            }

            [data-testid="stAlert"] p {
                color: #0f172a !important;
                font-weight: 500 !important;
            }

            pre, code {
                color: #0f172a !important;
                background-color: #f8fafc !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
