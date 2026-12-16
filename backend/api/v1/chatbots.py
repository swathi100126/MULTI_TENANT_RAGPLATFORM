from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.chatbot import ChatbotCreate
from backend.dependencies import (
    get_current_user,
    get_authenticated_database
)

router = APIRouter()


@router.post("/chatbots")
def create_chatbot(
    request: ChatbotCreate,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):
    try:
        user_id = str(current_user["user"].id)

        # Check whether the user belongs to this organisation
        membership = (
            supabase.table("organization_members")
            .select("id")
            .eq("organization_id", request.organization_id)
            .eq("user_id", user_id)
            .execute()
        )

        if not membership.data:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this organization"
            )

        # Create chatbot
        response = supabase.table("chatbots").insert({
            "organization_id": request.organization_id,
            "name": request.name,
            "description": request.description,
            "status": "draft"
        }).execute()

        return {
            "message": "Chatbot created successfully",
            "chatbot": response.data
        }

    except HTTPException:
        raise

    except Exception as error:
        print("CHATBOT CREATION ERROR:", repr(error))

        raise HTTPException(
            status_code=400,
            detail="Could not create chatbot"
        )
@router.get("/chatbots")
def get_my_chatbots(
    organization_id: str,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):
    try:
        user_id = str(current_user["user"].id)

        # Verify organization membership
        membership = (
            supabase.table("organization_members")
            .select("id")
            .eq("organization_id", organization_id)
            .eq("user_id", user_id)
            .execute()
        )

        if not membership.data:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this organization"
            )

        # Fetch chatbots belonging to this organization
        response = (
            supabase.table("chatbots")
            .select("*")
            .eq("organization_id", organization_id)
            .execute()
        )

        return {
            "chatbots": response.data
        }

    except HTTPException:
        raise

    except Exception as error:
        print("CHATBOT FETCH ERROR:", repr(error))

        raise HTTPException(
            status_code=400,
            detail="Could not retrieve chatbots"
        )