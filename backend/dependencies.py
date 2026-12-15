from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database.connection import get_supabase_client

security = HTTPBearer()


def get_database():
    return get_supabase_client()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        supabase = get_supabase_client()
        response = supabase.auth.get_user(token)

        if not response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token"
            )

        return {
            "user": response.user,
            "token": token
        }

    except HTTPException:
        raise

    except Exception as error:
        print("AUTHENTICATION ERROR:", repr(error))

        raise HTTPException(
            status_code=401,
            detail="Authentication failed"
        )


def get_authenticated_database(
    current_user=Depends(get_current_user)
):
    supabase = get_supabase_client()

    token = current_user["token"]

    # Authenticate database requests
    supabase.postgrest.auth(token)

    # Authenticate Storage requests
    supabase.storage.session.headers["Authorization"] = (
        f"Bearer {token}"
    )

    supabase.storage._headers["Authorization"] = (
        f"Bearer {token}"
    )

    return supabase