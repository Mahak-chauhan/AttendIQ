
from src.database.config import get_supabase_client


def register_teacher(email, password, name):
    client = get_supabase_client()

    return client.auth.sign_up({
        "email": email.strip(),
        "password": password,
        "options": {
            "data": {"name": name.strip()}
        }
    })


def teacher_login(email, password):
    client = get_supabase_client()

    return client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password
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
