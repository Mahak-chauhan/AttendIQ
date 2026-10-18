
import streamlit as st


def home_screen():
    st.title("AttendIQ")
    st.subheader("AI-Powered Attendance System")

    st.write(
        "Manage classroom attendance with AI-powered "
        "face and voice recognition."
    )

    st.divider()

    st.header("Choose Your Portal")

    student_col, teacher_col = st.columns(2, gap="large")

    with student_col:
        st.subheader("🎓 I'm a Student")
        st.write(
            "Join courses and view your attendance records."
        )

        if st.button(
            "Student Portal",
            key="student_portal",
            type="primary",
            use_container_width=True,
        ):
            st.session_state["login_type"] = "student"
            st.rerun()

    with teacher_col:
        st.subheader("👩‍🏫 I'm a Teacher")
        st.write(
            "Manage courses, enroll students, and record attendance."
        )

        if st.button(
            "Teacher Portal",
            key="teacher_portal",
            type="primary",
            use_container_width=True,
        ):
            st.session_state["login_type"] = "teacher"
            st.rerun()

