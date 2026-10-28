
import streamlit as st
import tempfile
from datetime import datetime
from pathlib import Path

from src.components.share_subject_dialog import share_subject_dialog
from src.face_recognition.face_detector import detect_faces
from src.face_recognition.face_matcher import find_best_match
from src.database.db import (
    register_teacher,
    teacher_login,
    teacher_logout,
    create_subject,
    get_teacher_subjects,
    enroll_student,
    get_enrolled_students,
    get_enrolled_students_with_embeddings,
    record_confirmed_attendance,
    get_teacher_attendance_records,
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

            # Load real values using the database helpers already in the project.
            subjects = []
            total_enrollments = 0
            attendance_records = []
            subjects_error = None
            attendance_error = None

            try:
                subjects = get_teacher_subjects(teacher_user_id) or []
                for subject in subjects:
                    try:
                        students = get_enrolled_students(subject["id"]) or []
                        total_enrollments += len(students)
                    except Exception:
                        # Keep the dashboard usable if one subject's enrollment
                        # list cannot be loaded; explain the limitation below.
                        subjects_error = "Some enrollment counts could not be loaded."
            except Exception as error:
                subjects_error = str(error)

            try:
                attendance_records = get_teacher_attendance_records(
                    teacher_user_id
                ) or []
            except Exception as error:
                attendance_error = str(error)

            # A class session is counted once per subject and calendar date,
            # even if several students have attendance rows for that session.
            class_sessions = set()
            for record in attendance_records:
                timestamp = record.get("timestamp")
                subject_key = record.get("subject_id") or record.get("subject_code") or record.get("subject_name")
                if timestamp and subject_key:
                    class_sessions.add((str(subject_key), str(timestamp)[:10]))

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("My Subjects", len(subjects))

            with col2:
                st.metric("Student Enrollments", total_enrollments)

            with col3:
                st.metric(
                    "Classes Held",
                    len(class_sessions) if not attendance_error else "—",
                )

            if subjects_error:
                st.warning(
                    "Subject or enrollment statistics may be incomplete. "
                    "Details: " + subjects_error
                )
            if attendance_error:
                st.info(
                    "Class-session statistics are unavailable because the "
                    "secure attendance-records query could not be loaded. "
                    "Your subjects and enrollment count are still shown."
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
            st.write(
                "Capture a photo, review possible matches, and explicitly "
                "confirm attendance only after verifying the student's identity."
            )

            try:
                subjects = get_teacher_subjects(teacher_user_id)

                if not subjects:
                    st.info(
                        "Create a subject in My Subjects before taking attendance."
                    )
                else:
                    subject_options = {
                        (
                            f"{subject['name']} "
                            f"({subject['subject_code']}) — "
                            f"{subject['section']}"
                        ): subject
                        for subject in subjects
                    }

                    selected_label = st.selectbox(
                        "Select Subject",
                        options=list(subject_options.keys()),
                        key="attendance_subject_selector",
                    )
                    selected_subject = subject_options[selected_label]
                    subject_id = int(selected_subject["id"])

                    st.caption(
                        "Only enrolled students with stored face embeddings are considered."
                    )
                    st.warning(
                        "Face matching is only a candidate aid, not proof of identity. "
                        "Attendance is saved only after the teacher explicitly confirms it."
                    )

                    st.markdown("### Upload Classroom Photos")
                    st.write(
                        "Upload several classroom photos from the same class session. "
                        "AttendIQ will combine repeated candidate matches across photos."
                    )
                    uploaded_photos = st.file_uploader(
                        "Choose classroom photos",
                        type=["jpg", "jpeg", "png"],
                        accept_multiple_files=True,
                        key="attendance_classroom_photos",
                        help="Select multiple JPG or PNG images. Clear photos with visible faces work best.",
                    )

                    analyze_clicked = st.button(
                        "Analyze Classroom Photos",
                        type="primary",
                        key="analyze_attendance_photos",
                        disabled=not uploaded_photos,
                    )

                    if analyze_clicked and uploaded_photos:
                        temp_paths = []
                        try:
                            known_students = get_enrolled_students_with_embeddings(
                                subject_id
                            )
                            if not known_students:
                                st.session_state["attendance_analysis_results"] = {
                                    "subject_id": subject_id,
                                    "students": [],
                                    "photos_processed": 0,
                                    "faces_detected": 0,
                                    "unmatched_faces": 0,
                                    "message": (
                                        "No enrolled students with valid face embeddings were found. "
                                        "Students must register their faces first."
                                    ),
                                }
                            else:
                                normalized_students = [
                                    {
                                        **student,
                                        "student_id": student.get(
                                            "student_id", student.get("id")
                                        ),
                                    }
                                    for student in known_students
                                ]
                                matched_students = {}
                                photos_processed = 0
                                faces_detected = 0
                                unmatched_faces = 0
                                face_number = 0
                                processing_errors = []

                                with st.spinner(
                                    f"Analyzing {len(uploaded_photos)} classroom photo(s)..."
                                ):
                                    for uploaded_photo in uploaded_photos:
                                        suffix = Path(uploaded_photo.name).suffix.lower()
                                        if suffix not in {".jpg", ".jpeg", ".png"}:
                                            processing_errors.append(
                                                f"Skipped unsupported file: {uploaded_photo.name}"
                                            )
                                            continue

                                        temp_path = None
                                        try:
                                            with tempfile.NamedTemporaryFile(
                                                suffix=suffix, delete=False
                                            ) as temp_file:
                                                temp_file.write(uploaded_photo.getvalue())
                                                temp_path = Path(temp_file.name)
                                                temp_paths.append(temp_path)

                                            _, detected_faces = detect_faces(temp_path)
                                            photos_processed += 1
                                            faces_detected += len(detected_faces)

                                            for face_data in detected_faces:
                                                face_number += 1
                                                candidates = find_best_match(
                                                    face_data["embedding"],
                                                    normalized_students,
                                                )
                                                if not candidates or not isinstance(candidates[0], dict):
                                                    unmatched_faces += 1
                                                    continue

                                                candidate = candidates[0]
                                                candidate_id = candidate.get(
                                                    "student_id", candidate.get("id")
                                                )
                                                try:
                                                    candidate_id = int(candidate_id)
                                                except (TypeError, ValueError):
                                                    unmatched_faces += 1
                                                    continue

                                                distance = candidate.get(
                                                    "distance", candidate.get("score")
                                                )
                                                try:
                                                    distance = float(distance)
                                                except (TypeError, ValueError):
                                                    distance = None

                                                candidate_name = (
                                                    candidate.get("name")
                                                    or candidate.get("student_name")
                                                    or "Unknown candidate"
                                                )
                                                existing = matched_students.get(candidate_id)
                                                if existing is None:
                                                    matched_students[candidate_id] = {
                                                        "id": candidate_id,
                                                        "name": candidate_name,
                                                        "appearances": 1,
                                                        "best_distance": distance,
                                                    }
                                                else:
                                                    existing["appearances"] += 1
                                                    old_distance = existing.get("best_distance")
                                                    if distance is not None and (
                                                        old_distance is None or distance < old_distance
                                                    ):
                                                        existing["best_distance"] = distance
                                        except Exception as photo_error:
                                            processing_errors.append(
                                                f"{uploaded_photo.name}: {photo_error}"
                                            )
                                        finally:
                                            # Keep temporary files until processing is complete;
                                            # all are removed in the outer finally block.
                                            pass

                                student_results = sorted(
                                    matched_students.values(),
                                    key=lambda item: item["name"].casefold(),
                                )
                                message = None
                                if photos_processed == 0:
                                    message = "No photos could be processed. Check the file types and try again."
                                elif faces_detected == 0:
                                    message = "No faces were detected in the uploaded photos. Try clearer photos with good lighting."

                                st.session_state["attendance_analysis_results"] = {
                                    "subject_id": subject_id,
                                    "students": student_results,
                                    "photos_processed": photos_processed,
                                    "faces_detected": faces_detected,
                                    "unmatched_faces": unmatched_faces,
                                    "processing_errors": processing_errors,
                                    "message": message,
                                }
                        except Exception as error:
                            st.error(f"Classroom photo analysis failed: {error}")
                        finally:
                            for temp_path in temp_paths:
                                try:
                                    temp_path.unlink(missing_ok=True)
                                except OSError:
                                    pass

                    # Keep the proposed list across Streamlit reruns caused by confirmation buttons.
                    saved_analysis = st.session_state.get(
                        "attendance_analysis_results"
                    )
                    if saved_analysis and saved_analysis.get("subject_id") == subject_id:
                        st.markdown("### Classroom Analysis Results")
                        if saved_analysis.get("message"):
                            st.info(saved_analysis["message"])

                        st.write(
                            f"Photos processed: **{saved_analysis.get('photos_processed', 0)}** · "
                            f"Faces detected: **{saved_analysis.get('faces_detected', 0)}** · "
                            f"Unmatched faces: **{saved_analysis.get('unmatched_faces', 0)}**"
                        )

                        for processing_error in saved_analysis.get("processing_errors", []):
                            st.warning(processing_error)

                        student_results = saved_analysis.get("students", [])
                        if student_results:
                            st.caption(
                                f"Found {len(student_results)} unique student candidate(s) across the uploaded photos. "
                                "Repeated matches are combined; no attendance is saved automatically."
                            )
                            for candidate in student_results:
                                candidate_id = int(candidate["id"])
                                distance = candidate.get("best_distance")
                                distance_text = (
                                    f"{distance:.4f}" if distance is not None else "unavailable"
                                )
                                with st.container(border=True):
                                    st.markdown(
                                        f"**{candidate['name']}** (Student ID: {candidate_id})"
                                    )
                                    st.write(
                                        f"Appeared as a top candidate: {candidate['appearances']} time(s) · "
                                        f"Best embedding distance: {distance_text}"
                                    )
                                    st.caption(
                                        "A lower distance indicates a closer embedding, not proof of identity. "
                                        "Review the original classroom photos and verify identity independently."
                                    )
                                    verified = st.checkbox(
                                        "I independently verified this student's identity and want to record them present.",
                                        key=f"attendance_verified_{subject_id}_{candidate_id}",
                                    )
                                    if st.button(
                                        "Confirm and Save Attendance",
                                        key=f"confirm_attendance_{subject_id}_{candidate_id}",
                                        disabled=not verified,
                                        type="primary",
                                    ):
                                        try:
                                            result = record_confirmed_attendance(
                                                candidate_id, subject_id
                                            )
                                            if result is True or result == [True]:
                                                st.success(
                                                    f"Attendance saved for {candidate['name']}."
                                                )
                                            else:
                                                st.success(
                                                    f"Attendance request completed for {candidate['name']}. "
                                                    "If the student was already marked present today, the database may reject a duplicate."
                                                )
                                            st.session_state.pop(
                                                f"attendance_verified_{subject_id}_{candidate_id}",
                                                None,
                                            )
                                        except Exception as error:
                                            st.error(
                                                f"Attendance was not saved for {candidate['name']}: {error}"
                                            )
                        elif not saved_analysis.get("message"):
                            st.info(
                                "No candidate matches were found. Check face registration and image quality."
                            )

            except Exception as error:
                st.error(f"Could not load the attendance workspace: {error}")

        # =====================================
        # ATTENDANCE RECORDS
        # =====================================
        elif selected_page == "Attendance Records":

            st.subheader("Attendance Records")
            st.write("Search and filter attendance history for your classes.")

            try:
                records = get_teacher_attendance_records(teacher_user_id) or []

                if not records:
                    st.info("No attendance records were found for your subjects.")
                else:
                    display_records = []
                    for record in records:
                        timestamp = record.get("timestamp", "") or ""
                        parsed_timestamp = None

                        if timestamp:
                            try:
                                parsed_timestamp = datetime.fromisoformat(
                                    str(timestamp).replace("Z", "+00:00")
                                )
                            except (ValueError, TypeError):
                                parsed_timestamp = None

                        display_records.append({
                            "Date & time (UTC)": str(timestamp),
                            "Student": str(record.get("student_name", "") or ""),
                            "Student ID": str(record.get("student_id", "") or ""),
                            "Subject": str(record.get("subject_name", "") or ""),
                            "Subject code": str(record.get("subject_code", "") or ""),
                            "Section": str(record.get("section", "") or ""),
                            "_date": parsed_timestamp.date() if parsed_timestamp else None,
                        })

                    st.markdown("### Search and Filters")
                    search_text = st.text_input(
                        "Search records",
                        placeholder="Student name, ID, subject, code, or section...",
                        key="attendance_records_search",
                    ).strip().casefold()

                    valid_dates = [row["_date"] for row in display_records if row["_date"]]
                    start_date = None
                    end_date = None

                    if valid_dates:
                        date_col1, date_col2 = st.columns(2)
                        with date_col1:
                            start_date = st.date_input(
                                "Start date",
                                value=min(valid_dates),
                                key="attendance_records_start_date",
                            )
                        with date_col2:
                            end_date = st.date_input(
                                "End date",
                                value=max(valid_dates),
                                key="attendance_records_end_date",
                            )
                    else:
                        st.caption("Date filtering is unavailable because the returned records have no valid timestamps.")

                    if start_date and end_date and start_date > end_date:
                        st.warning("Start date must be on or before end date.")
                    else:
                        filtered_records = []
                        for row in display_records:
                            searchable_text = " ".join([
                                row["Student"], row["Student ID"], row["Subject"],
                                row["Subject code"], row["Section"],
                            ]).casefold()

                            if search_text and search_text not in searchable_text:
                                continue

                            record_date = row["_date"]
                            if start_date and end_date:
                                if record_date is None or record_date < start_date or record_date > end_date:
                                    continue

                            filtered_records.append(row)

                        metric_col1, metric_col2 = st.columns(2)
                        with metric_col1:
                            st.metric("Matching Records", len(filtered_records))
                        with metric_col2:
                            unique_students = {
                                row["Student ID"] for row in filtered_records if row["Student ID"]
                            }
                            st.metric("Unique Students", len(unique_students))

                        if filtered_records:
                            table_records = [
                                {key: value for key, value in row.items() if key != "_date"}
                                for row in filtered_records
                            ]
                            st.dataframe(
                                table_records,
                                use_container_width=True,
                                hide_index=True,
                            )
                        else:
                            st.info("No records match your search and date filters.")

                    st.caption("Timestamps are displayed in UTC, as returned by Supabase.")

            except Exception as error:
                st.error(
                    "Could not load attendance records. Check that the secure "
                    "get_my_teacher_attendance database function is installed. "
                    f"Details: {error}"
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
