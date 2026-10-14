
import streamlit as st


ROSE = "#D94F78"
SLATE = "#303746"
SOFT_BACKGROUND = "#FFF7F8"
WHITE = "#FFFFFF"


def apply_theme():
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {SOFT_BACKGROUND};
            color: {SLATE};
        }}

        h1, h2, h3 {{
            color: {SLATE};
        }}

        .stButton > button {{
            background-color: {ROSE};
            color: {WHITE};
            border: none;
            border-radius: 8px;
            padding: 0.55rem 1rem;
        }}

        .stButton > button:hover {{
            background-color: {SLATE};
            color: {WHITE};
        }}

        [data-testid="stAlert"] {{
            border-radius: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
