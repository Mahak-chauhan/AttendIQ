
import io
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.database.db import (
    register_student,
    student_login,
    student_logout,
    get_student_profile,
    get_student_subjects,
    join_subject_by_code,
    get_enrolled_students_with_embeddings,
    save_student_face_embedding,
    get_my_student_attendance,
)
from src.face_recognition.face_detector import detect_faces
from src.database.db import save_student_voice_embedding
from src.database.db import get_my_voice_embedding
from src.face_recognition.voice_matcher import (
    generate_voice_embedding,
    compare_voice_embeddings,
)


def student_screen():
    st.title("🎓 AttendIQ — Student Portal")

    user = st.session_state.get("student_user")

    if user:
        show_student_dashboard(user)
    else:
        show_student_auth()


def show_student_auth():
    login_tab, register_tab = st.tabs(["Login", "Register"])

    # =============================================
    # STUDENT LOGIN
    # =============================================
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
                    st.error("Login failed. Check your credentials.")
                else:
                    st.session_state["student_user"] = {
                        "id": user.id,
                        "email": user.email,
                    }
                    st.session_state["login_type"] = "student"
                    st.rerun()

            except Exception:
                st.error(
                    "Login failed. Check your credentials "
                    "and email verification status."
                )

    # =============================================
    # STUDENT REGISTRATION
    # =============================================
    with register_tab:
        st.subheader("Create Student Account")

        with st.form("student_register_form"):
            name = st.text_input(
                "Full name",
                key="student_register_name",
            )
            email = st.text_input(
                "Email",
                key="student_register_email",
            )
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
            if not name.strip() or not email.strip() or not password:
                st.error("Please fill in all registration fields.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            else:
                try:
                    response = register_student(
                        email.strip(),
                        password,
                        name.strip(),
                    )

                    if response.user is None:
                        st.error("Registration was not completed.")

                    elif response.session is None:
                        st.success(
                            "Account created! Check your email "
                            "for verification, then log in."
                        )

                    else:
                        st.success(
                            "Account created successfully. "
                            "You can now log in."
                        )

                except Exception:
                    st.error(
                        "Registration failed. Check the email "
                        "and try again if the account already exists."
                    )


def register_face_from_photo(photo_bytes, filename):
    """Detect exactly one face and save its embedding."""

    temporary_path = None

    try:
        suffix = Path(filename).suffix.lower()

        if suffix not in {".jpg", ".jpeg", ".png"}:
            raise ValueError("Please use a JPG or PNG image.")

        # Write the image to a temporary file for the existing detector.
        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False,
        ) as temporary_file:
            temporary_file.write(photo_bytes)
            temporary_path = temporary_file.name

        _, detected_faces = detect_faces(temporary_path)

        if len(detected_faces) == 0:
            return False, (
                "No face detected. Try a clear, front-facing photo "
                "with good lighting."
            )

        if len(detected_faces) > 1:
            return False, (
                "Multiple faces detected. Please use a photo "
                "containing only one person."
            )

        embedding = detected_faces[0]["embedding"]

        if len(embedding) != 128:
            return False, "The generated face embedding is invalid."

        save_student_face_embedding(embedding)

        return True, "Face embedding saved successfully."

    finally:
        if temporary_path:
            Path(temporary_path).unlink(missing_ok=True)


def show_student_dashboard(user):
    st.subheader("Student Dashboard")

    if st.session_state.pop("subject_join_success", False):
        st.success("Subject enrollment successful!")

    overview_tab, attendance_tab, biometrics_tab = st.tabs([
        "Overview & Subjects",
        "Attendance History",
        "Biometrics Registration",
    ])

    # =============================================
    # TAB 1: OVERVIEW & SUBJECTS
    # =============================================
    with overview_tab:
        try:
            profile = get_student_profile(user["id"])
            if profile:
                st.write(f"Welcome, **{profile['name']}**!")
            else:
                st.warning(
                    "Student profile not found. "
                    "Please check your account setup."
                )
        except Exception:
            st.error("Unable to load your student profile.")

        st.write(f"Email: {user['email']}")
        st.divider()

        # Join Subject
        st.subheader("➕ Join a Subject")
        st.write("Enter the subject code provided by your teacher.")

        with st.form("join_subject_form"):
            subject_code = st.text_input(
                "Subject Code",
                placeholder="Example: BCS541",
                key="join_subject_code",
            )
            join_submitted = st.form_submit_button("Join Subject")

        if join_submitted:
            if not subject_code.strip():
                st.warning("Please enter a subject code.")
            else:
                try:
                    join_subject_by_code(subject_code)
                    st.session_state["subject_join_success"] = True
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not join subject: {error}")

        st.divider()

        # Enrolled Subjects
        st.subheader("📚 My Subjects")
        try:
            subjects = get_student_subjects(user["id"])
            if subjects:
                st.write(f"You are enrolled in {len(subjects)} subject(s).")
                for subject in subjects:
                    with st.container(border=True):
                        st.markdown(f"### {subject['name']}")
                        st.write(f"**Subject code:** {subject['subject_code']}")
                        st.write(f"**Section:** {subject['section']}")
            else:
                st.info(
                    "You haven't enrolled in any subjects yet. "
                    "Enter a subject code above to join one."
                )
        except Exception:
            st.error("Unable to load your enrolled subjects.")
            st.caption(
                "Please check the student enrollment and "
                "subject-read policies in Supabase."
            )

    # =============================================
    # TAB 2: ATTENDANCE HISTORY
    # =============================================
    with attendance_tab:
        st.subheader("📅 My Attendance")
        st.caption(
            "These are attendance records saved for your account. "
            "A percentage is not shown because the system does not yet "
            "track every class session, including classes you missed."
        )

        try:
            attendance_records = get_my_student_attendance()

            if not attendance_records:
                st.info(
                    "No attendance records were found yet. "
                    "Once your teacher confirms attendance, it will appear here."
                )
            else:
                total_recorded = len(attendance_records)
                subject_counts = {}
                display_records = []

                for record in attendance_records:
                    subject_code = record.get("subject_code") or "N/A"
                    subject_name = record.get("subject_name") or "Unknown subject"
                    section_name = record.get("section") or "N/A"
                    subject_key = (
                        record.get("subject_id"),
                        subject_name,
                        subject_code,
                        section_name,
                    )
                    subject_counts[subject_key] = subject_counts.get(subject_key, 0) + 1

                    raw_timestamp = record.get("attendance_timestamp")
                    formatted_timestamp = "Unknown date"
                    parsed_date = None
                    if raw_timestamp:
                        try:
                            parsed_timestamp = datetime.fromisoformat(
                                str(raw_timestamp).replace("Z", "+00:00")
                            )
                            formatted_timestamp = parsed_timestamp.strftime(
                                "%d %b %Y, %I:%M %p UTC"
                            )
                            parsed_date = parsed_timestamp.date()
                        except (TypeError, ValueError):
                            formatted_timestamp = str(raw_timestamp)

                    display_records.append({
                        "Date & time": formatted_timestamp,
                        "Subject": subject_name,
                        "Subject code": subject_code,
                        "Section": section_name,
                        "_date": parsed_date,
                    })

                metric_col, subject_col = st.columns(2)
                metric_col.metric("Total Recorded Attendances", total_recorded)
                subject_col.metric("Subjects With Attendance", len(subject_counts))

                st.markdown("#### Subject-wise Summary")
                summary_rows = [
                    {
                        "Subject": s_name,
                        "Subject code": s_code,
                        "Section": sec_name,
                        "Recorded attendances": count,
                    }
                    for (_, s_name, s_code, sec_name), count
                    in subject_counts.items()
                ]
                st.dataframe(
                    summary_rows,
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown("#### Search and Filter Records")

                f_col1, f_col2 = st.columns(2)
                with f_col1:
                    search_query = st.text_input(
                        "Search by subject name or code",
                        key="student_attendance_search",
                    ).strip().lower()

                with f_col2:
                    student_subjects = []
                    try:
                        student_subjects = get_student_subjects(user["id"]) or []
                    except Exception:
                        pass
                    subject_filter_options = ["All Subjects"] + [
                        f"{s['name']} ({s['subject_code']})"
                        for s in student_subjects
                    ]
                    selected_subj_filter = st.selectbox(
                        "Filter by Subject",
                        options=subject_filter_options,
                        key="student_attendance_subject_filter",
                    )

                valid_dates = [r["_date"] for r in display_records if r["_date"]]
                s_start_date = None
                s_end_date = None
                if valid_dates:
                    d_col1, d_col2 = st.columns(2)
                    with d_col1:
                        s_start_date = st.date_input(
                            "Start date",
                            value=min(valid_dates),
                            key="student_records_start_date",
                        )
                    with d_col2:
                        s_end_date = st.date_input(
                            "End date",
                            value=max(valid_dates),
                            key="student_records_end_date",
                        )

                filtered_records = []
                for row in display_records:
                    if search_query:
                        if (
                            search_query not in row["Subject"].lower()
                            and search_query not in row["Subject code"].lower()
                        ):
                            continue

                    if selected_subj_filter != "All Subjects":
                        matched_s = False
                        for s in student_subjects:
                            label = f"{s['name']} ({s['subject_code']})"
                            if label == selected_subj_filter:
                                if (
                                    row["Subject code"] == s["subject_code"]
                                    and row["Subject"] == s["name"]
                                ):
                                    matched_s = True
                                break
                        if not matched_s:
                            continue

                    if s_start_date and s_end_date:
                        r_date = row["_date"]
                        if r_date is None or r_date < s_start_date or r_date > s_end_date:
                            continue

                    filtered_records.append(row)

                st.caption(f"Showing {len(filtered_records)} of {total_recorded} records")

                if filtered_records:
                    clean_table = [
                        {k: v for k, v in row.items() if k != "_date"}
                        for row in filtered_records
                    ]
                    st.dataframe(
                        clean_table,
                        use_container_width=True,
                        hide_index=True,
                    )

                    # Personal CSV Export
                    df_student_csv = pd.DataFrame(clean_table)
                    student_csv_buffer = io.StringIO()
                    df_student_csv.to_csv(student_csv_buffer, index=False)
                    st.download_button(
                        label="📥 Export My Attendance (CSV)",
                        data=student_csv_buffer.getvalue(),
                        file_name=f"my_attendance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        key="download_student_attendance_csv",
                    )
                else:
                    st.info("No records match your selected filters.")

        except Exception as error:
            st.error("Unable to load your attendance history.")
            st.caption(
                "Please confirm the get_my_student_attendance SQL function "
                "exists in Supabase and that your student session is active."
            )
            st.exception(error)

    # =============================================
    # TAB 3: BIOMETRICS REGISTRATION
    # =============================================
    with biometrics_tab:
        # Camera-based Face Registration
        st.subheader("📸 Register Your Face")
        st.write(
            "Use your laptop webcam or phone camera to capture a selfie. "
            "You can also upload a photo if camera capture is unavailable."
        )

        capture_tab, upload_tab = st.tabs(["Take a Photo", "Upload a Photo"])

        with capture_tab:
            camera_photo = st.camera_input(
                "Capture a clear, front-facing photo",
                key="face_registration_camera",
            )
            if camera_photo is not None:
                if st.button(
                    "Register Captured Face",
                    key="register_captured_face_button",
                ):
                    try:
                        with st.spinner("Processing your face..."):
                            success, message = register_face_from_photo(
                                camera_photo.getvalue(),
                                "camera_capture.jpg",
                            )
                        if success:
                            st.success(message)
                        else:
                            st.warning(message)
                    except Exception as error:
                        st.error(f"Face registration failed: {error}")

        with upload_tab:
            uploaded_photo = st.file_uploader(
                "Choose a JPG or PNG face photo",
                type=["jpg", "jpeg", "png"],
                key="face_registration_upload",
            )
            if uploaded_photo is not None:
                if st.button(
                    "Register Uploaded Face",
                    key="register_uploaded_face_button",
                ):
                    try:
                        with st.spinner("Processing your face..."):
                            success, message = register_face_from_photo(
                                uploaded_photo.getvalue(),
                                uploaded_photo.name,
                            )
                        if success:
                            st.success(message)
                        else:
                            st.warning(message)
                    except Exception as error:
                        st.error(f"Face registration failed: {error}")

        # Face-Embedding Retrieval Test
        st.divider()
        st.subheader("🧪 Face Recognition Test")
        st.caption("This test checks stored embeddings. It does not record attendance.")
        try:
            test_subjects = get_student_subjects(user["id"])
            if not test_subjects:
                st.info("Join a subject before testing face embeddings.")
            else:
                subject_options = {
                    f"{subject['name']} ({subject['subject_code']})": subject
                    for subject in test_subjects
                }
                selected_label = st.selectbox(
                    "Choose a subject to test",
                    list(subject_options.keys()),
                    key="embedding_test_subject",
                )
                selected_subject = subject_options[selected_label]

                if st.button("Load Embedding Results", key="load_embedding_results_button"):
                    students = get_enrolled_students_with_embeddings(selected_subject["id"])
                    st.success("Supabase query completed.")
                    st.write("Students with valid face embeddings:", len(students))
                    if students:
                        for student in students:
                            st.write(
                                f"Student ID: {student['id']} | "
                                f"Name: {student['name']} | "
                                f"Embedding length: {len(student['embedding'])}"
                            )
                    else:
                        st.info("No valid face embeddings were found for this subject.")
        except Exception as error:
            st.error(f"Could not retrieve face embeddings: {error}")

        # Voice Registration
        st.divider()
        st.subheader("🎙️ Register Your Voice")
        st.write(
            "Upload a clear recording of your normal speaking voice. "
            "This saves a voice embedding for future comparison; it does not "
            "prove identity or automatically mark attendance."
        )
        st.caption(
            "Use a short recording with speech, minimal background noise, and no other person speaking."
        )
        st.markdown("#### Record your voice now")
        st.caption(
            "Click the microphone recorder, allow browser microphone access, "
            "speak naturally for about 5–10 seconds, then stop the recording."
        )

        recorded_voice = st.audio_input(
            "Record a voice sample",
            sample_rate=16000,
            key="student_voice_registration_recorder",
        )
        if recorded_voice is not None:
            st.audio(recorded_voice.getvalue(), format="audio/wav")
            if st.button("Register Recorded Voice", key="register_student_voice_button"):
                try:
                    with st.spinner("Processing your recorded voice..."):
                        embedding = generate_voice_embedding(
                            recorded_voice.getvalue(),
                            "recorded_voice.wav",
                        )
                        save_student_voice_embedding(embedding)
                    st.success("Voice embedding registered successfully.")
                except Exception as error:
                    st.error(f"Voice registration failed: {error}")

        # Voice Verification
        st.divider()
        st.subheader("🔊 Voice Verification")
        st.write(
            "Record a fresh sample to compare it with your registered voice. "
            "This displays a similarity score only; it does not prove identity "
            "or automatically mark attendance."
        )

        verification_audio = st.audio_input(
            "Record a fresh voice sample",
            sample_rate=16000,
            key="student_voice_verification_recorder",
        )
        if verification_audio is not None:
            st.audio(verification_audio.getvalue(), format="audio/wav")
            if st.button("Compare Voice", key="compare_student_voice_button"):
                try:
                    with st.spinner("Comparing voice samples..."):
                        registered_embedding = get_my_voice_embedding()
                        if registered_embedding is None:
                            st.warning(
                                "No registered voice was found. Please register your voice first."
                            )
                        else:
                            new_embedding = generate_voice_embedding(
                                verification_audio.getvalue(),
                                "verification_voice.wav",
                            )
                            similarity = compare_voice_embeddings(
                                registered_embedding,
                                new_embedding,
                            )
                            st.metric("Voice Similarity", f"{similarity:.3f}")
                            st.info(
                                "This score measures embedding similarity only. "
                                "No identity or attendance decision was made."
                            )
                except Exception as error:
                    st.error(f"Voice comparison failed: {error}")

    # =============================================
    # LOGOUT
    # =============================================
    st.divider()

    if st.button("Logout", key="student_logout_button"):
        try:
            student_logout()
        finally:
            st.session_state.pop("student_user", None)
            st.session_state.pop("subject_join_success", None)
            st.session_state["login_type"] = None
            st.rerun()
