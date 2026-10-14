
import streamlit as st

from src.screens.home_screen import home_screen
from src.screens.student_screen import student_screen
from src.screens.teacher_screen import teacher_screen


def main():
    st.set_page_config(
        page_title="AttendIQ - AI Attendance",
        page_icon="🎓",
        layout="wide",
    )

    from src.ui.theme import apply_theme
    apply_theme()

    if "login_type" not in st.session_state:
        st.session_state["login_type"] = None

    match st.session_state["login_type"]:
        case "student":
            student_screen()
        case "teacher":
            teacher_screen()
        case None:
            home_screen()


if __name__ == "__main__":
    main()
