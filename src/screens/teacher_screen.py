
import streamlit as st

from src.database.db import (
    register_teacher,
    teacher_login,
    teacher_logout,
)


def teacher_screen():
    st.title("AttendIQ — Teacher Portal")
    st.write("Sign in or create your teacher account.")

    if st.session_state.get("teacher_user_id"):
        st.success(
            f"Welcome, {st.session_state.get('teacher_name', 'Teacher')}!"
        )
        st.write("You are signed in to AttendIQ.")

        if st.button("Logout"):
            try:
                teacher_logout()
            except Exception as error:
                st.error(f"Logout failed: {error}")
            finally:
                st.session_state.pop("teacher_user_id", None)
                st.session_state.pop("teacher_name", None)
                st.session_state.pop("teacher_email", None)
                st.session_state["login_type"] = None
                st.rerun()

        return

    if st.button("Back to Home"):
        st.session_state["login_type"] = None
        st.rerun()

    login_tab, register_tab = st.tabs(
        ["Teacher Login", "Register"]
    )

    with login_tab:
        st.subheader("Welcome Back")

        email = st.text_input("Email", key="teacher_login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="teacher_login_password",
        )

        if st.button("Login", key="teacher_login_button"):
            if not email.strip() or not password:
                st.warning("Please enter your email and password.")
            else:
                try:
                    response = teacher_login(email, password)
                    user = response.user
                    session = response.session

                    if user and session:
                        st.session_state["teacher_user_id"] = user.id
                        st.session_state["teacher_email"] = user.email
                        st.session_state["teacher_name"] = (
                            (user.user_metadata or {}).get("name")
                            or user.email
                        )
                        st.session_state["login_type"] = "teacher"
                        st.rerun()
                    else:
                        st.info(
                            "Check your email for a confirmation link, "
                            "then try logging in."
                        )

                except Exception as error:
                    st.error(f"Login failed: {error}")

    with register_tab:
        st.subheader("Create Teacher Account")

        name = st.text_input("Full Name", key="teacher_register_name")
        email = st.text_input("Email", key="teacher_register_email")
        password = st.text_input(
            "Create Password",
            type="password",
            key="teacher_register_password",
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="teacher_confirm_password",
        )

        if st.button("Create Account", key="teacher_register_button"):
            if not all([
                name.strip(),
                email.strip(),
                password,
                confirm_password,
            ]):
                st.warning("Please fill in all fields.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            elif len(password) < 8:
                st.warning("Use a password with at least 8 characters.")
            else:
                try:
                    response = register_teacher(email, password, name)

                    if response.session and response.user:
                        st.success(
                            "Account created and signed in successfully."
                        )
                    else:
                        st.success(
                            "Registration submitted. Check your email "
                            "to confirm your account before logging in."
                        )

                except Exception as error:
                    st.error(f"Registration failed: {error}")
