
import streamlit as st


def student_screen():
    st.title("AttendIQ — Student Portal")
    st.write("Welcome to the student portal.")

    if st.button("Back to Home"):
        st.session_state["login_type"] = None
        st.rerun()
