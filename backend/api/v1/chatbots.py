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
@router.patch("/chatbots/{chatbot_id}/publish")
def publish_chatbot(
    chatbot_id: str,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):
    try:
        user_id = str(current_user["user"].id)

        # 1. Find the chatbot
        chatbot = (
            supabase.table("chatbots")
            .select("id, organization_id, status")
            .eq("id", chatbot_id)
            .limit(1)
            .execute()
        )

        if not chatbot.data:
            raise HTTPException(
                status_code=404,
                detail="Chatbot not found"
            )

        chatbot_data = chatbot.data[0]
        organization_id = chatbot_data["organization_id"]

        # 2. Verify organization membership and role
        membership = (
            supabase.table("organization_members")
            .select("id, role")
            .eq("organization_id", organization_id)
            .eq("user_id", user_id)
            .limit(1)
            .execute()
        )

        if not membership.data:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this organization"
            )

        user_role = (membership.data[0].get("role") or "").lower()

        if user_role != "owner":
            raise HTTPException(
                status_code=403,
                detail="Only the organization owner can publish this chatbot"
            )

        # 3. Check for at least one completed document
        documents = (
            supabase.table("documents")
            .select("id")
            .eq("organization_id", organization_id)
            .eq("chatbot_id", chatbot_id)
            .eq("status", "completed")
            .limit(1)
            .execute()
        )

        if not documents.data:
            raise HTTPException(
                status_code=400,
                detail="Upload and process at least one document before publishing"
            )

        # 4. Publish chatbot
        response = (
            supabase.table("chatbots")
            .update({"status": "published"})
            .eq("id", chatbot_id)
            .eq("organization_id", organization_id)
            .select("id, status")
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=400,
                detail="Chatbot status could not be updated"
            )

        return {
            "message": "Chatbot published successfully",
            "chatbot": response.data
        }

    except HTTPException:
        raise

    except Exception as error:
        print("CHATBOT PUBLISH ERROR:", repr(error))

        raise HTTPException(
            status_code=400,
            detail="Could not publish chatbot"
        )
