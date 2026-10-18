
import streamlit as st

from src.components.share_subject_dialog import share_subject_dialog
from src.database.db import (
    register_teacher,
    teacher_login,
    teacher_logout,
    create_subject,
    get_teacher_subjects,
    enroll_student,
    get_enrolled_students,
)


def teacher_screen():

    # =========================================
    # TEACHER DASHBOARD
    # =========================================
    if st.session_state.get("teacher_user_id"):

        teacher_user_id = st.session_state["teacher_user_id"]
        teacher_name = st.session_state.get("teacher_name", "Teacher")
        teacher_email = st.session_state.get("teacher_email", "")

        # Process navigation before creating the radio widget.
        if "navigate_to_teacher_page" in st.session_state:
            st.session_state["teacher_dashboard_navigation"] = (
                st.session_state.pop("navigate_to_teacher_page")
            )

        # -------------------------------------
        # SIDEBAR
        # -------------------------------------
        with st.sidebar:
            st.markdown(
                """
                <div style="padding: 8px 0 20px 0;">
                    <h2 style="margin-bottom: 0; color: #303746;">
                        Attend<span style="color: #B85C75;">IQ</span>
                    </h2>
                    <p style="color: #697386; font-size: 13px;">
                        Teacher Workspace
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.divider()
            st.caption("WORKSPACE")

            selected_page = st.radio(
                "Navigation",
                [
                    "Overview",
                    "My Subjects",
                    "Take Attendance",
                    "Attendance Records",
                ],
                key="teacher_dashboard_navigation",
                label_visibility="collapsed",
            )

            st.divider()
            st.caption("SIGNED IN AS")
            st.markdown(f"**{teacher_name}**")
            st.caption(teacher_email)

            if st.button(
                "Logout",
                key="teacher_sidebar_logout",
                use_container_width=True,
            ):
                try:
                    teacher_logout()
                except Exception as error:
                    st.error(f"Logout error: {error}")
                else:
                    for key in [
                        "teacher_user_id",
                        "teacher_name",
                        "teacher_email",
                        "teacher_dashboard_navigation",
                        "navigate_to_teacher_page",
                    ]:
                        st.session_state.pop(key, None)

                    st.session_state["login_type"] = None
                    st.rerun()

        # -------------------------------------
        # PAGE HEADER
        # -------------------------------------
        st.caption("TEACHER WORKSPACE")
        st.title(f"Welcome back, {teacher_name}")
        st.write("Manage your subjects and attendance from one place.")
        st.divider()

        # =====================================
        # OVERVIEW
        # =====================================
        if selected_page == "Overview":

            st.subheader("Dashboard Overview")
            st.caption("Your teaching activity at a glance.")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("My Subjects", "—")

            with col2:
                st.metric("Total Students", "—")

            with col3:
                st.metric("Classes Held", "—")

            st.info(
                "Dashboard statistics will be available after we connect "
                "student and attendance data."
            )

            st.write("")
            st.subheader("Quick Actions")

            action1, action2 = st.columns(2)

            with action1:
                with st.container(border=True):
                    st.markdown("### My Subjects")
                    st.write("Create subjects and manage enrollment.")

                    if st.button(
                        "View Subjects",
                        key="overview_subjects",
                        use_container_width=True,
                    ):
                        st.session_state["navigate_to_teacher_page"] = (
                            "My Subjects"
                        )
                        st.rerun()

            with action2:
                with st.container(border=True):
                    st.markdown("### Take Attendance")
                    st.write("Prepare to record class attendance.")

                    if st.button(
                        "Open Attendance",
                        key="overview_attendance",
                        use_container_width=True,
                    ):
                        st.session_state["navigate_to_teacher_page"] = (
                            "Take Attendance"
                        )
                        st.rerun()

        # =====================================
        # MY SUBJECTS
        # =====================================
        elif selected_page == "My Subjects":

            st.subheader("My Subjects")
            st.write(
                "Create subjects, share class QR codes, and manage "
                "your enrolled students."
            )

            # ---------------------------------
            # CREATE SUBJECT
            # ---------------------------------
            with st.container(border=True):
                st.markdown("### Create a Subject")
                st.caption("Add a subject to your teaching workspace.")

                with st.form("create_subject_form", clear_on_submit=True):

                    subject_name = st.text_input(
                        "Subject Name",
                        placeholder="e.g. Database Management Systems",
                    )

                    subject_code = st.text_input(
                        "Subject Code",
                        placeholder="e.g. CS302",
                    )

                    section = st.text_input(
                        "Section",
                        placeholder="e.g. CSE-21",
                    )

                    submitted = st.form_submit_button(
                        "Create Subject",
                        use_container_width=True,
                    )

                if submitted:

                    if not all(
                        [
                            subject_name.strip(),
                            subject_code.strip(),
                            section.strip(),
                        ]
                    ):
                        st.warning("Please fill in all subject fields.")

                    else:
                        try:
                            result = create_subject(
                                user_id=teacher_user_id,
                                subject_code=subject_code,
                                name=subject_name,
                                section=section,
                            )

                            if result:
                                st.success(
                                    f"Subject '{subject_name.strip()}' "
                                    "created successfully!"
                                )
                                st.rerun()
                            else:
                                st.warning(
                                    "No subject was returned. "
                                    "Please check the database."
                                )

                        except Exception as error:
                            st.error(f"Could not create subject: {error}")

            # ---------------------------------
            # LOAD TEACHER'S SUBJECTS
            # ---------------------------------
            st.write("")
            st.divider()
            st.markdown("### Your Subjects")

            try:
                subjects = get_teacher_subjects(teacher_user_id)

                if not subjects:
                    st.info(
                        "You haven't created any subjects yet. "
                        "Create a subject above to get started."
                    )

                else:
                    st.caption(f"{len(subjects)} subject(s) found.")

                    subject_options = {
                        (
                            f"{subject['name']} "
                            f"({subject['subject_code']}) — "
                            f"{subject['section']}"
                        ): subject
                        for subject in subjects
                    }

                    # ---------------------------------
                    # DISPLAY SUBJECTS AND QR SHARING
                    # ---------------------------------
                    for subject in subjects:
                        with st.container(border=True):

                            subject_col, share_col = st.columns([3, 1])

                            with subject_col:
                                st.markdown(f"#### {subject['name']}")
                                st.caption("SUBJECT CODE")
                                st.write(subject["subject_code"])
                                st.caption(f"Section: {subject['section']}")

                            with share_col:
                                st.write("")
                                if st.button(
                                    "Share Class",
                                    key=f"share_subject_{subject['id']}",
                                    use_container_width=True,
                                ):
                                    share_subject_dialog(
                                        subject["name"],
                                        subject["subject_code"],
                                    )

                    # ---------------------------------
                    # ENROLL STUDENT
                    # ---------------------------------
                    st.write("")
                    st.divider()
                    st.subheader("Enroll a Student")
                    st.write(
                        "Choose one of your subjects and enter "
                        "the student's name."
                    )

                    with st.container(border=True):

                        with st.form(
                            "enroll_student_form",
                            clear_on_submit=True,
                        ):

                            selected_label = st.selectbox(
                                "Select Subject",
                                options=list(subject_options.keys()),
                            )

                            student_name = st.text_input(
                                "Student Full Name",
                                placeholder="Enter the student's full name",
                            )

                            enroll_submitted = st.form_submit_button(
                                "Enroll Student",
                                use_container_width=True,
                            )

                        if enroll_submitted:

                            if not student_name.strip():
                                st.warning(
                                    "Please enter the student's name."
                                )

                            else:
                                selected_subject = subject_options[
                                    selected_label
                                ]

                                try:
                                    student_id = enroll_student(
                                        student_name=student_name,
                                        subject_id=selected_subject["id"],
                                    )

                                    st.success(
                                        "Student enrolled successfully! "
                                        f"Student ID: {student_id}"
                                    )
                                    st.rerun()

                                except Exception as error:
                                    st.error(
                                        "Could not enroll the student. "
                                        f"Details: {error}"
                                    )

                    # ---------------------------------
                    # VIEW ENROLLED STUDENTS
                    # ---------------------------------
                    st.write("")
                    st.divider()
                    st.subheader("Enrolled Students")

                    selected_view_label = st.selectbox(
                        "Choose a subject to view its students",
                        options=list(subject_options.keys()),
                        key="enrolled_students_subject_selector",
                    )

                    selected_view_subject = subject_options[
                        selected_view_label
                    ]

                    try:
                        enrolled_students = get_enrolled_students(
                            selected_view_subject["id"]
                        )

                        if not enrolled_students:
                            st.info(
                                "No students are enrolled in this subject yet."
                            )

                        else:
                            st.caption(
                                f"{len(enrolled_students)} student(s) enrolled."
                            )

                            for student in enrolled_students:
                                with st.container(border=True):
                                    col1, col2 = st.columns([3, 1])

                                    with col1:
                                        st.write(student["name"])

                                    with col2:
                                        st.caption(
                                            f"Student ID: {student['id']}"
                                        )

                    except Exception as error:
                        st.error(
                            "Could not load enrolled students. "
                            f"Details: {error}"
                        )

            except Exception as error:
                st.error(f"Could not load your subjects: {error}")

        # =====================================
        # TAKE ATTENDANCE
        # =====================================
        elif selected_page == "Take Attendance":

            st.subheader("Take Attendance")
            st.write("Record attendance for a selected class.")

            st.info(
                "Attendance capture will be implemented after we connect "
                "student identification and attendance recording."
            )

        # =====================================
        # ATTENDANCE RECORDS
        # =====================================
        elif selected_page == "Attendance Records":

            st.subheader("Attendance Records")
            st.write("Review the attendance history for your classes.")

            st.info(
                "Attendance records will appear here after attendance "
                "recording is implemented."
            )

        return

    # =========================================
    # LOGIN AND REGISTRATION
    # =========================================
    st.title("AttendIQ")
    st.subheader("Teacher Portal")
    st.write(
        "Sign in to your account or register to access your workspace."
    )

    if st.button("← Back to Home", key="teacher_back_home"):
        st.session_state["login_type"] = None
        st.rerun()

    login_tab, register_tab = st.tabs(
        ["Teacher Login", "Create Account"]
    )

    # -----------------------------------------
    # LOGIN
    # -----------------------------------------
    with login_tab:

        st.subheader("Welcome Back")

        with st.form("teacher_login_form"):

            email = st.text_input(
                "Email Address",
                key="teacher_login_email",
                placeholder="you@example.com",
            )

            password = st.text_input(
                "Password",
                type="password",
                key="teacher_login_password",
                placeholder="Enter your password",
            )

            login_submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True,
            )

        if login_submitted:

            if not email.strip() or not password:
                st.warning("Please enter your email and password.")

            else:
                try:
                    response = teacher_login(email, password)

                    user = response.user
                    session = response.session

                    if user and session:
                        st.session_state["teacher_user_id"] = user.id
                        st.session_state["teacher_email"] = (
                            user.email or email.strip()
                        )
                        st.session_state["teacher_name"] = (
                            (user.user_metadata or {}).get("name")
                            or user.email
                            or "Teacher"
                        )
                        st.session_state["login_type"] = "teacher"
                        st.rerun()

                    else:
                        st.warning(
                            "Login could not be completed. Check your "
                            "email confirmation and try again."
                        )

                except Exception as error:
                    st.error(f"Login failed: {error}")

    # -----------------------------------------
    # REGISTRATION
    # -----------------------------------------
    with register_tab:

        st.subheader("Create Teacher Account")

        with st.form("teacher_registration_form"):

            name = st.text_input(
                "Full Name",
                key="teacher_register_name",
                placeholder="Enter your full name",
            )

            email = st.text_input(
                "Email Address",
                key="teacher_register_email",
                placeholder="you@example.com",
            )

            password = st.text_input(
                "Create Password",
                type="password",
                key="teacher_register_password",
                placeholder="At least 8 characters",
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="teacher_confirm_password",
                placeholder="Re-enter your password",
            )

            register_submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True,
            )

        if register_submitted:

            if not all(
                [
                    name.strip(),
                    email.strip(),
                    password,
                    confirm_password,
                ]
            ):
                st.warning("Please fill in all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.warning(
                    "Please use a password with at least 8 characters."
                )

            else:
                try:
                    response = register_teacher(
                        email,
                        password,
                        name,
                    )

                    if response.session and response.user:
                        st.success(
                            "Account created successfully. You can now "
                            "sign in to your teacher workspace."
                        )
                    else:
                        st.success(
                            "Registration submitted. If email confirmation "
                            "is enabled, confirm your email before signing in."
                        )

                except Exception as error:
                    st.error(f"Registration failed: {error}")
