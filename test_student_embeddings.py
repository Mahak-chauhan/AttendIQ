
import streamlit as st

from src.database.db import (
    get_student_subjects,
    get_enrolled_students_with_embeddings,
)


st.set_page_config(page_title="AttendIQ - Embedding Test")

st.title("AttendIQ - Face Embedding Test")

# Use the same session key as student_screen.py.
user = st.session_state.get("student_user")

if not user:
    st.warning(
        "Please log in through the AttendIQ student portal first."
    )
    st.stop()

# Fetch subjects belonging to the logged-in student.
try:
    subjects = get_student_subjects(user["id"])
except Exception as error:
    st.error(f"Could not load your subjects: {error}")
    st.stop()

if not subjects:
    st.info("You are not enrolled in any subjects yet.")
    st.stop()

subject_options = {
    f"{subject['name']} ({subject['subject_code']})": subject
    for subject in subjects
}

selected_name = st.selectbox(
    "Select a subject",
    list(subject_options.keys()),
)

selected_subject = subject_options[selected_name]

if st.button("Check face embeddings"):
    try:
        students = get_enrolled_students_with_embeddings(
            selected_subject["id"]
        )

        st.success("Supabase query completed successfully.")
        st.write(
            "Students with valid face embeddings:",
            len(students),
        )

        if students:
            for student in students:
                st.write(
                    f"Student ID: {student['id']} | "
                    f"Name: {student['name']} | "
                    f"Embedding length: {len(student['embedding'])}"
                )
        else:
            st.info(
                "No valid face embeddings were found. "
                "The enrolled students may not have registered "
                "their faces yet."
            )

    except Exception as error:
        st.error(f"Could not retrieve face embeddings: {error}")
