
from src.database.config import supabase


def register_teacher(email, password, name):
    """Register a teacher using Supabase Authentication."""
    response = supabase.auth.sign_up({
        "email": email.strip(),
        "password": password,
        "options": {
            "data": {
                "name": name.strip()
            }
        }
    })
    return response


def teacher_login(email, password):
    """Sign in a teacher using Supabase Authentication."""
    response = supabase.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password
    })
    return response


def teacher_logout():
    """Sign out the current Supabase Auth session."""
    supabase.auth.sign_out()


def get_teacher_profile(user_id):
    """Fetch the profile belonging to the signed-in teacher."""
    response = (
        supabase.table("teachers")
        .select("id, auth_user_id, username, name")
        .eq("auth_user_id", user_id)
        .maybe_single()
        .execute()
    )
    return response.data
