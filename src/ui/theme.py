
import streamlit as st


ROSE = "#B85C75"
ROSE_HOVER = "#98445C"
ROSE_LIGHT = "#F7E9ED"

SLATE = "#303746"
MUTED = "#697386"

BACKGROUND = "#F3F4F6"
WHITE = "#FFFFFF"
BORDER = "#E1E4E8"


def apply_theme():
    """Apply consistent styling across all AttendIQ pages."""

    st.markdown(
        f"""
        <style>
        /* Main application */
        .stApp {{
            background-color: {BACKGROUND};
            color: {SLATE};
        }}

        /* Main content spacing */
        .block-container {{
            max-width: 1200px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }}

        /* Typography */
        h1, h2, h3, h4 {{
            color: {SLATE} !important;
            font-weight: 650 !important;
            letter-spacing: -0.4px;
        }}

        p, label, li {{
            color: {SLATE};
        }}

        [data-testid="stCaptionContainer"] {{
            color: {MUTED};
        }}

        /* Buttons */
        .stButton > button,
        .stFormSubmitButton > button {{
            background-color: {ROSE};
            color: {WHITE};
            border: 1px solid {ROSE};
            border-radius: 8px;
            padding: 0.55rem 1rem;
            font-weight: 600;
            transition: background-color 0.2s ease;
        }}

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {{
            background-color: {ROSE_HOVER};
            color: {WHITE};
            border-color: {ROSE_HOVER};
        }}

        /* Text inputs and dropdowns */
        .stTextInput input,
        .stTextArea textarea {{
            background-color: {WHITE};
            border-radius: 8px;
            border-color: {BORDER};
        }}

        /* Dashboard metrics */
        [data-testid="stMetric"] {{
            background-color: {WHITE};
            border: 1px solid {BORDER};
            border-radius: 12px;
            padding: 1.1rem 1.2rem;
        }}

        [data-testid="stMetricLabel"] {{
            color: {MUTED};
        }}

        [data-testid="stMetricValue"] {{
            color: {SLATE};
            font-weight: 650;
        }}

        /* Tabs and radio controls */
        [data-testid="stTabs"] button {{
            font-weight: 550;
        }}

        /* Alerts */
        [data-testid="stAlert"] {{
            border-radius: 10px;
        }}

        /* Expanders */
        [data-testid="stExpander"] {{
            background-color: {WHITE};
            border: 1px solid {BORDER};
            border-radius: 10px;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {WHITE};
            border-right: 1px solid {BORDER};
        }}

        /* Horizontal dividers */
        hr {{
            border-color: {BORDER};
        }}

        /* Footer spacing */
        footer {{
            visibility: hidden;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
