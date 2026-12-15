from fastapi import APIRouter, Depends, HTTPException
from database.connection import get_supabase_client
from backend.schemas.auth import SignupRequest, LoginRequest

router = APIRouter()


@router.post("/auth/signup")
def signup(
    request: SignupRequest,
    supabase=Depends(get_supabase_client)
):
    try:
        response = supabase.auth.sign_up({
            "email": request.email,
            "password": request.password
        })

        return {
            "message": "Signup successful. Check your email if confirmation is required.",
            "user_id": response.user.id if response.user else None
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Signup failed. Please check your details."
        )


@router.post("/auth/login")
def login(
    request: LoginRequest,
    supabase=Depends(get_supabase_client)
):
    try:
        response = supabase.auth.sign_in_with_password({
            "email": request.email,
            "password": request.password
        })

        if not response.session:
            raise HTTPException(
                status_code=401,
                detail="Login session unavailable. Check email confirmation."
            )

        return {
            "message": "Login successful",
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "user_id": response.user.id
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Login failed. Check your email and password."
        )