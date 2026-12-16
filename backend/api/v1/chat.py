from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.chat import ChatQueryRequest
from backend.dependencies import (
    get_current_user,
    get_authenticated_database
)

from rag.retriever import retrieve_relevant_chunks
from rag.llm_generator import generate_answer

router = APIRouter()


@router.post("/chat/ask")
def ask_chatbot(
    request: ChatQueryRequest,
    current_user=Depends(get_current_user),
    supabase=Depends(get_authenticated_database)
):
    try:
        user_id = str(current_user["user"].id)

        # Step 1: Verify organization membership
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

        # Step 2: Verify chatbot belongs to the organization
        chatbot = (
            supabase.table("chatbots")
            .select("id")
            .eq("id", request.chatbot_id)
            .eq("organization_id", request.organization_id)
            .execute()
        )

        if not chatbot.data:
            raise HTTPException(
                status_code=404,
                detail="Chatbot not found in this organization"
            )

        # Step 3: Retrieve relevant document chunks
        results = retrieve_relevant_chunks(
            supabase=supabase,
            organization_id=request.organization_id,
            chatbot_id=request.chatbot_id,
            question=request.question,
            match_count=5
        )

        if not results:
            return {
                "answer": (
                    "I could not find relevant information "
                    "in the uploaded documents."
                ),
                "sources": []
            }

        # Step 4: Prepare context for the LLM
        context = "\n\n".join(
            result["chunk_text"] for result in results
        )

        # Step 5: Generate AI answer
        answer = generate_answer(
            question=request.question,
            context=context
        )

        return {
            "question": request.question,
            "answer": answer,
            "sources": results
        }

    except HTTPException:
        raise

    except Exception as error:
        print("CHAT ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not generate chatbot answer"
        )