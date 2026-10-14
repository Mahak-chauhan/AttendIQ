
from src.database.config import supabase

try:
    response = supabase.table("teachers").select("id").limit(1).execute()
    print("Supabase connection successful!")
    print("The teachers table is accessible.")
except Exception as error:
    print("Connection or table check failed.")
    print(type(error).__name__, error)
