
from src.database.config import get_supabase_client


# =============================================
# TEACHER AUTHENTICATION
# =============================================

def register_teacher(email, password, name):
    client = get_supabase_client()

    return client.auth.sign_up({
        "email": email.strip(),
        "password": password,
        "options": {
            "data": {
                "name": name.strip(),
                "role": "teacher",
            }
        },
    })


def teacher_login(email, password):
    client = get_supabase_client()

    return client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password,
    })


def teacher_logout():
    client = get_supabase_client()
    client.auth.sign_out()


def get_teacher_profile(user_id):
    client = get_supabase_client()

    response = (
        client.table("teachers")
        .select("id, auth_user_id, username, name")
        .eq("auth_user_id", user_id)
        .maybe_single()
        .execute()
    )

    return response.data


def get_teacher_id(user_id):
    profile = get_teacher_profile(user_id)

    if not profile:
        raise ValueError("Teacher profile not found.")

    return profile["id"]


# =============================================
# TEACHER SUBJECTS
# =============================================

def create_subject(user_id, subject_code, name, section):
    client = get_supabase_client()
    teacher_id = get_teacher_id(user_id)

    subject_code = subject_code.strip().upper()
    name = name.strip()
    section = section.strip()

    if not subject_code or not name or not section:
        raise ValueError("Please fill in all subject fields.")

    response = (
        client.table("subjects")
        .insert({
            "subject_code": subject_code,
            "name": name,
            "section": section,
            "teacher_id": teacher_id,
        })
        .execute()
    )

    return response.data


def get_teacher_subjects(user_id):
    client = get_supabase_client()
    teacher_id = get_teacher_id(user_id)

    response = (
        client.table("subjects")
        .select("id, subject_code, name, section")
        .eq("teacher_id", teacher_id)
        .order("name")
        .execute()
    )

    return response.data or []


def enroll_student(student_name, subject_id):
    client = get_supabase_client()
    student_name = student_name.strip()

    if not student_name:
        raise ValueError("Please enter the student's name.")

    if not subject_id:
        raise ValueError("Please select a subject.")

    response = client.rpc(
        "enroll_student_in_subject",
        {
            "p_name": student_name,
            "p_subject_id": int(subject_id),
        },
    ).execute()

    return response.data


def get_enrolled_students(subject_id):
    """Fetch student IDs and names for a subject."""

    client = get_supabase_client()

    if not subject_id:
        raise ValueError("Please select a subject.")

    response = (
        client.table("subject_students")
        .select("student_id, students(id, name)")
        .eq("subject_id", int(subject_id))
        .order("student_id")
        .execute()
    )

    students = []

    for enrollment in response.data or []:
        student = enrollment.get("students")

        if student:
            students.append({
                "id": student["id"],
                "name": student["name"],
            })

    return students


def get_enrolled_students_with_embeddings(subject_id):
    """
    Fetch enrolled students with valid stored face embeddings.

    Each returned record contains:
        id: Student database ID
        name: Student name
        embedding: 128-dimensional face embedding

    Students without a valid embedding are skipped.
    """

    client = get_supabase_client()

    if not subject_id:
        raise ValueError("Please select a subject.")

    response = (
        client.table("subject_students")
        .select("student_id, students(id, name, face_embedding)")
        .eq("subject_id", int(subject_id))
        .order("student_id")
        .execute()
    )

    students = []

    for enrollment in response.data or []:
        student = enrollment.get("students")

        if not student:
            continue

        embedding = student.get("face_embedding")

        # JSONB embeddings should be lists containing 128 numbers.
        if not isinstance(embedding, list) or len(embedding) != 128:
            continue

        # Reject malformed embeddings.
        try:
            if any(
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                for value in embedding
            ):
                continue
        except TypeError:
            continue

        students.append({
            "id": student["id"],
            "name": student["name"],
            "embedding": embedding,
        })

    return students


# =============================================
# STUDENT AUTHENTICATION
# =============================================

def register_student(email, password, name):
    client = get_supabase_client()

    name = name.strip()
    email = email.strip()

    if not name or not email or not password:
        raise ValueError("Please fill in all registration fields.")

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    return client.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "name": name,
                "role": "student",
            }
        },
    })


def student_login(email, password):
    client = get_supabase_client()

    return client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password,
    })


def student_logout():
    client = get_supabase_client()
    client.auth.sign_out()


def get_student_profile(user_id):
    client = get_supabase_client()

    response = (
        client.table("students")
        .select("id, auth_user_id, name")
        .eq("auth_user_id", user_id)
        .maybe_single()
        .execute()
    )

    return response.data


def get_student_id(user_id):
    profile = get_student_profile(user_id)

    if not profile:
        raise ValueError(
            "Student profile not found. Please check your account setup."
        )

    return profile["id"]


# =============================================
# STUDENT SUBJECT ENROLLMENT
# =============================================

def join_subject_by_code(subject_code):
    client = get_supabase_client()
    subject_code = subject_code.strip().upper()

    if not subject_code:
        raise ValueError("Please enter a subject code.")

    response = client.rpc(
        "enroll_student_by_code",
        {"p_subject_code": subject_code},
    ).execute()

    return response.data


def get_student_subjects(user_id):
    """Fetch subjects enrolled by the authenticated student."""

    client = get_supabase_client()
    student_id = get_student_id(user_id)

    response = (
        client.table("subject_students")
        .select(
            "subject_id, subjects(id, subject_code, name, section)"
        )
        .eq("student_id", student_id)
        .execute()
    )

    subjects = []

    for enrollment in response.data or []:
        subject = enrollment.get("subjects")

        if subject:
            subjects.append({
                "id": subject["id"],
                "subject_code": subject["subject_code"],
                "name": subject["name"],
                "section": subject["section"],
            })

    return subjects

def save_student_face_embedding(embedding):
    """
    Save a face embedding for the currently authenticated student.
    The Supabase SQL function determines which student to update.
    """
    import math

    if not isinstance(embedding, (list, tuple)) or len(embedding) != 128:
        raise ValueError(
            "Face embedding must contain exactly 128 values."
        )

    validated_embedding = []

    for value in embedding:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Embedding values must be numbers.")

        if not math.isfinite(value):
            raise ValueError("Embedding values must be finite.")

        validated_embedding.append(float(value))

    client = get_supabase_client()

    response = client.rpc(
        "save_my_face_embedding",
        {"p_embedding": validated_embedding},
    ).execute()

    return response.data

def record_confirmed_attendance(student_id: int, subject_id: int):
    """
    Record attendance through the secure Supabase RPC function.
    The database verifies teacher ownership, student enrollment,
    and duplicate attendance.
    """
    if isinstance(student_id, bool) or not isinstance(student_id, int):
        raise ValueError("Student ID must be an integer.")

    if isinstance(subject_id, bool) or not isinstance(subject_id, int):
        raise ValueError("Subject ID must be an integer.")

    client = get_supabase_client()

    response = client.rpc(
        "record_confirmed_attendance",
        {
            "p_student_id": student_id,
            "p_subject_id": subject_id,
        },
    ).execute()

    return response.data

def get_teacher_attendance_records(user_id: str):
    """Fetch attendance records for the authenticated teacher."""
    if not user_id:
        raise ValueError("Teacher authentication is required.")

    client = get_supabase_client()
    response = client.rpc("get_my_teacher_attendance").execute()
    return response.data or []

def get_my_student_attendance():
    """Fetch attendance records belonging to the authenticated student."""
    client = get_supabase_client()

    response = client.rpc(
        "get_my_student_attendance"
    ).execute()

    return response.data or []

def save_student_voice_embedding(embedding):
    """Save a voice embedding for the currently authenticated student."""
    import math

    if not isinstance(embedding, (list, tuple)) or len(embedding) != 256:
        raise ValueError("Voice embedding must contain exactly 256 values.")

    validated_embedding = []

    for value in embedding:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Voice embedding values must be numbers.")

        if not math.isfinite(value):
            raise ValueError("Voice embedding values must be finite.")

        validated_embedding.append(float(value))

    client = get_supabase_client()

    response = client.rpc(
        "save_my_voice_embedding",
        {"p_embedding": validated_embedding},
    ).execute()

    return response.data

def save_student_voice_embedding(embedding):
    """Save a validated voice embedding for the authenticated student."""
    import math

    if not isinstance(embedding, (list, tuple)) or len(embedding) != 256:
        raise ValueError("Voice embedding must contain exactly 256 values.")

    validated_embedding = []

    for value in embedding:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Voice embedding values must be numbers.")

        if not math.isfinite(value):
            raise ValueError("Voice embedding values must be finite.")

        validated_embedding.append(float(value))

    client = get_supabase_client()
    response = client.rpc(
        "save_my_voice_embedding",
        {"p_embedding": validated_embedding},
    ).execute()

    return response.data

def get_my_voice_embedding():
    """Retrieve the voice embedding for the authenticated student."""
    client = get_supabase_client()

    response = client.rpc(
        "get_my_voice_embedding"
    ).execute()

    embedding = response.data

    if embedding is None:
        return None

    if not isinstance(embedding, list) or len(embedding) != 256:
        raise ValueError(
            "The stored voice embedding has an invalid format."
        )

    import math

    validated = []

    for value in embedding:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("The stored voice embedding contains invalid values.")

        if not math.isfinite(value):
            raise ValueError("The stored voice embedding contains non-finite values.")

        validated.append(float(value))

    return validated
