
from src.database.config import get_supabase_client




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
        }
    })

def teacher_login(email, password):
    """Sign in a teacher using Supabase Auth."""

    client = get_supabase_client()

    return client.auth.sign_in_with_password(
        {
            "email": email.strip(),
            "password": password,
        }
    )


def teacher_logout():
    """Sign out the current teacher."""

    client = get_supabase_client()
    client.auth.sign_out()


# =============================================
# TEACHER PROFILE
# =============================================

def get_teacher_profile(user_id):
    """Get the database profile linked to an Auth user."""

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
    """Return the database teacher ID for an authenticated user."""

    profile = get_teacher_profile(user_id)

    if not profile:
        raise ValueError(
            "Teacher profile not found. Please check your teacher account."
        )

    return profile["id"]




def create_subject(user_id, subject_code, name, section):
    """Create a subject owned by the authenticated teacher."""

    client = get_supabase_client()
    teacher_id = get_teacher_id(user_id)

    subject_code = subject_code.strip().upper()
    name = name.strip()
    section = section.strip()

    if not subject_code or not name or not section:
        raise ValueError("Please fill in all subject fields.")

    response = (
        client.table("subjects")
        .insert(
            {
                "subject_code": subject_code,
                "name": name,
                "section": section,
                "teacher_id": teacher_id,
            }
        )
        .execute()
    )

    return response.data


def get_teacher_subjects(user_id):
    """Fetch subjects belonging to the authenticated teacher."""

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
    """
    Enroll a student in a subject using the controlled
    Supabase database function.
    """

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
    """
    Retrieve students enrolled in a subject.

    Supabase Row Level Security must allow the current
    teacher to access the requested enrollment records.
    """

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
            students.append(
                {
                    "id": student["id"],
                    "name": student["name"],
                }
            )

    return students

# =============================================
# STUDENT AUTHENTICATION
# =============================================

def register_student(email, password, name):
    """Register a student using Supabase Auth."""

    client = get_supabase_client()

    name = name.strip()
    email = email.strip()

    if not name or not email or not password:
        raise ValueError("Please fill in all registration fields.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    return client.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "name": name,
                "role": "student",
            }
        }
    })


def student_login(email, password):
    """Sign in a student using Supabase Auth."""

    client = get_supabase_client()

    return client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password,
    })


def student_logout():
    """Sign out the current user."""

    client = get_supabase_client()
    client.auth.sign_out()


def get_student_profile(user_id):
    """Get the student record linked to an Auth account."""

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
    """Return the database student ID for an authenticated student."""

    profile = get_student_profile(user_id)

    if not profile:
        raise ValueError(
            "Student profile not found. Please contact support."
        )

    return profile["id"]
