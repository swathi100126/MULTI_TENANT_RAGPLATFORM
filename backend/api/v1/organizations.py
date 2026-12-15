from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.organization import OrganizationCreate
from backend.dependencies import (
    get_current_user,
    get_authenticated_database
)

router = APIRouter()


@router.post("/organizations")
def create_organization(
    request: OrganizationCreate,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):
    try:
        user_id = str(current_user["user"].id)

        response = supabase.table("organizations").insert({
            "name": request.name,
            "industry": request.industry,
            "created_by": user_id
        }).execute()

        organization = response.data[0]

        supabase.table("organization_members").insert({
            "organization_id": organization["id"],
            "user_id": user_id,
            "role": "owner"
        }).execute()

        return {
            "message": "Organization created successfully",
            "organization": organization
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not create organization"
        )