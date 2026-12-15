from supabase import create_client, Client
from backend.config import SUPABASE_URL, SUPABASE_KEY


def get_supabase_client() -> Client:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials are missing in .env")

    supabase: Client = create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )

    return supabase