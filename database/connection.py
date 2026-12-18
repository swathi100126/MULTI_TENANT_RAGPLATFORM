from supabase import create_client, Client

from backend.config import (
    SUPABASE_URL,
    SUPABASE_KEY,
    SUPABASE_SECRET_KEY
)


# Existing connection for authenticated application features
def get_supabase_client() -> Client:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials are missing in .env")

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )


# Separate server-side connection for public chatbot operations
def get_public_supabase_client() -> Client:
    if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
        raise ValueError("Supabase secret credentials are missing in .env")

    return create_client(
        SUPABASE_URL,
        SUPABASE_SECRET_KEY
    )