
import io
import os

import segno
import streamlit as st
from urllib.parse import urlencode, urlsplit, urlunsplit


@st.dialog("Share Class Link")
def share_subject_dialog(subject_name, subject_code):
    app_base_url = os.getenv(
        "APP_BASE_URL",
        "http://localhost:8501"
    ).rstrip("/")

    parts = urlsplit(app_base_url)
    query = urlencode({"join-code": subject_code})

    join_url = urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        query,
        ""
    ))

    st.subheader(subject_name)
    st.write("Share this link or let students scan the QR code.")

    qr = segno.make(join_url)

    output = io.BytesIO()
    qr.save(output, kind="png", scale=8, border=2)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Class joining link")
        st.code(join_url, language="text")
        st.code(subject_code, language="text")
        st.caption("Share this link or subject code with students.")

    with col2:
        st.markdown("#### Scan to join")
        st.image(
            output.getvalue(),
            caption="QR code for class enrollment",
            width="content"
        )
