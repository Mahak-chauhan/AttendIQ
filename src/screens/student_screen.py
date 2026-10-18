
import streamlit as st

from src.database.db import (
    register_student,
    student_login,
    student_logout,
    get_student_profile,
)


def student_screen():
    st.title("🎓 AttendIQ — Student Portal")

    # Check whether a student is already logged in.
    user = st.session_state.get("student_user")

    if user:
        show_student_dashboard(user)
    else:
        show_student_auth()


def show_student_auth():
    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        st.subheader("Student Login")

        with st.form("student_login_form"):
            email = st.text_input("Email", key="student_login_email")
            password = st.text_input(
                "Password",
                type="password",
                key="student_login_password",
            )
            submitted = st.form_submit_button("Login")

        if submitted:
            try:
                response = student_login(email, password)
                user = response.user

                if user is None:
                    st.error("Login failed. Please check your credentials.")
                else:
                    st.session_state["student_user"] = {
                        "id": user.id,
                        "email": user.email,
                    }
                    st.session_state["login_type"] = "student"
                    st.rerun()

            except Exception as error:
                st.error(f"Login failed: {error}")

    with register_tab:
        st.subheader("Create Student Account")

        with st.form("student_register_form"):
            name = st.text_input("Full name", key="student_register_name")
            email = st.text_input("Email", key="student_register_email")
            password = st.text_input(
                "Password (at least 8 characters)",
                type="password",
                key="student_register_password",
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password",
                key="student_confirm_password",
            )
            submitted = st.form_submit_button("Create Account")

        if submitted:
            if password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    response = register_student(email, password, name)

                    if response.user is None:
                        st.error(
                            "Registration was not completed. "
                            "Please check your details and try again."
                        )
                    elif response.session is None:
                        st.success(
                            "Account created! Check your email for a "
                            "verification link, then log in."
                        )
                    else:
                        st.success(
                            "Account created successfully. "
                            "You can now log in."
                        )

                except Exception as error:
                    st.error(f"Registration failed: {error}")


def show_student_dashboard(user):
    st.subheader("Student Dashboard")

    try:
        profile = get_student_profile(user["id"])

        if profile:
            st.write(f"Welcome, **{profile['name']}**!")
        else:
            st.warning(
                "Your student profile was not found. "
                "Please contact support."
            )

    except Exception:
        st.error(
            "Unable to load your student profile. "
            "Please check your database policies and account setup."
        )

    st.write(f"Email: {user['email']}")

    if st.button("Logout", key="student_logout_button"):
        try:
            student_logout()
        finally:
            st.session_state.pop("student_user", None)
            st.session_state["login_type"] = None
            st.rerun()
