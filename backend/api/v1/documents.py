import uuid

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException
)

from backend.dependencies import (
    get_current_user,
    get_authenticated_database
)

from rag.ingestion import ingest_pdf
from database.vector_store import store_document_chunks


router = APIRouter()

BUCKET_NAME = "organization-documnets"


# ==========================================
# 1. UPLOAD AND PROCESS PDF
# ==========================================

@router.post("/documents/upload")
async def upload_document(
    organization_id: str = Form(...),
    chatbot_id: str = Form(...),
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):

    document_id = str(uuid.uuid4())

    try:

        # Validate PDF
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )

        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        # Verify organization membership
        user_id = str(current_user["user"].id)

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
                detail="You do not belong to this organization"
            )

        # Verify chatbot belongs to organization
        chatbot = (
            supabase.table("chatbots")
            .select("id")
            .eq("id", chatbot_id)
            .eq("organization_id", organization_id)
            .execute()
        )

        if not chatbot.data:
            raise HTTPException(
                status_code=404,
                detail="Chatbot not found in this organization"
            )

        # Upload PDF to private Storage
        storage_path = (
            f"{organization_id}/{chatbot_id}/{document_id}.pdf"
        )

        supabase.storage.from_(BUCKET_NAME).upload(
            storage_path,
            file_content,
            {
                "content-type": "application/pdf",
                "upsert": "false"
            }
        )

        # Save document information
        supabase.table("documents").insert({
            "id": document_id,
            "organization_id": organization_id,
            "chatbot_id": chatbot_id,
            "filename": file.filename,
            "storage_path": storage_path,
            "status": "processing"
        }).execute()

        # Extract text and generate embeddings
        result = ingest_pdf(file_content)

        # Save chunks and embeddings
        saved_chunks = store_document_chunks(
            supabase=supabase,
            organization_id=organization_id,
            chatbot_id=chatbot_id,
            document_id=document_id,
            chunks=result["chunks"],
            embeddings=result["embeddings"]
        )

        # Mark document as completed
        supabase.table("documents").update({
            "status": "completed"
        }).eq("id", document_id).execute()

        return {
            "message": "PDF uploaded and processed successfully",
            "document_id": document_id,
            "filename": file.filename,
            "chunks_created": len(saved_chunks),
            "status": "completed"
        }

    except HTTPException:
        raise

    except ValueError:

        supabase.table("documents").update({
            "status": "failed"
        }).eq("id", document_id).execute()

        raise HTTPException(
            status_code=400,
            detail=(
                "This PDF appears to be blank or contains no readable "
                "text. Please upload a PDF with readable content."
            )
        )
    except Exception as error:

     print("DOCUMENT UPLOAD ERROR:", repr(error))

    raise HTTPException(
            status_code=500,
            detail=(
                "Something went wrong while processing your PDF. "
                "Please try again."
            )
        )


# ==========================================
# 2. GET ALL DOCUMENTS FOR A CHATBOT
# ==========================================

@router.get("/documents")
async def get_my_documents(
    organization_id: str,
    chatbot_id: str,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):

    # Verify organization membership
    user_id = str(current_user["user"].id)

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
            detail="You do not belong to this organization"
        )

    # Verify chatbot belongs to organization
    chatbot = (
        supabase.table("chatbots")
        .select("id")
        .eq("id", chatbot_id)
        .eq("organization_id", organization_id)
        .execute()
    )

    if not chatbot.data:
        raise HTTPException(
            status_code=404,
            detail="Chatbot not found in this organization"
        )

    # Retrieve all documents for this chatbot
    response = (
        supabase.table("documents")
        .select(
            "id, organization_id, chatbot_id, filename, status, created_at"
        )
        .eq("organization_id", organization_id)
        .eq("chatbot_id", chatbot_id)
        .order("created_at", desc=True)
        .execute()
    )

    return {
        "documents": response.data
    }
# ==========================================
# 3. DELETE AN UPLOADED DOCUMENT
# ==========================================

@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    organization_id: str,
    chatbot_id: str,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):
    # 1. Verify organization membership
    user_id = str(current_user["user"].id)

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
            detail="You do not belong to this organization"
        )

    # 2. Verify chatbot belongs to organization
    chatbot = (
        supabase.table("chatbots")
        .select("id")
        .eq("id", chatbot_id)
        .eq("organization_id", organization_id)
        .execute()
    )

    if not chatbot.data:
        raise HTTPException(
            status_code=404,
            detail="Chatbot not found in this organization"
        )

    # 3. Find the document
    document = (
        supabase.table("documents")
        .select("id, storage_path, filename")
        .eq("id", document_id)
        .eq("organization_id", organization_id)
        .eq("chatbot_id", chatbot_id)
        .execute()
    )

    if not document.data:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    document_record = document.data[0]
    storage_path = document_record["storage_path"]

    try:
        # 4. Delete original PDF from Supabase Storage
        supabase.storage.from_(BUCKET_NAME).remove(
            [storage_path]
        )

        # 5. Delete document database record
        # document_chunks are deleted automatically
        # because of ON DELETE CASCADE.
        deletion = (
            supabase.table("documents")
            .delete()
            .eq("id", document_id)
            .eq("organization_id", organization_id)
            .eq("chatbot_id", chatbot_id)
            .execute()
        )

        if not deletion.data:
            raise HTTPException(
                status_code=500,
                detail=(
                    "PDF was removed from storage, "
                    "but the database record could not be deleted. "
                    "Please contact the administrator."
                )
            )

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "filename": document_record["filename"]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("DOCUMENT DELETE ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Could not delete the document. Please try again."
        )
