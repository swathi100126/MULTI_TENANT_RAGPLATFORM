from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.config import (
    WOODNEST_ORGANIZATION_ID,
    WOODNEST_CHATBOT_ID
)

from database.connection import get_public_supabase_client
from rag.retriever import retrieve_relevant_chunks
from rag.llm_generator import generate_answer


router = APIRouter()


class PublicChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@router.post("/public/chat/ask")
def public_chat(request: PublicChatRequest):

    try:
        # 1. Check backend configuration
        if not WOODNEST_ORGANIZATION_ID or not WOODNEST_CHATBOT_ID:
            raise HTTPException(
                status_code=500,
                detail="WoodNest configuration is missing"
            )

        # 2. Create server-side Supabase connection
        supabase = get_public_supabase_client()

        # 3. Verify the fixed WoodNest chatbot
        chatbot = (
            supabase.table("chatbots")
            .select("id, status")
            .eq("id", WOODNEST_CHATBOT_ID)
            .eq("organization_id", WOODNEST_ORGANIZATION_ID)
            .limit(1)
            .execute()
        )

        if not chatbot.data:
            raise HTTPException(
                status_code=404,
                detail="WoodNest chatbot not found"
            )

        chatbot_status = chatbot.data[0]["status"]
        if chatbot_status != "published":
            raise HTTPException(
                status_code=403,
                detail="This chatbot is not published yet"
            )

        documents = (
            supabase.table("documents")
            .select("id")
            .eq("organization_id", WOODNEST_ORGANIZATION_ID)
            .eq("chatbot_id", WOODNEST_CHATBOT_ID)
            .eq("status", "completed")
            .limit(1)
            .execute()
        )

        if not documents.data:
            raise HTTPException(
                status_code=404,
                detail="No completed knowledge documents available"
            )

        # 4. Retrieve relevant document chunks
        results = retrieve_relevant_chunks(
            supabase=supabase,
            organization_id=WOODNEST_ORGANIZATION_ID,
            chatbot_id=WOODNEST_CHATBOT_ID,
            question=request.question,
            match_count=5
        )

        if not results:
            return {
                "question": request.question,
                "answer": (
                    "I could not find relevant information "
                    "in the uploaded documents."
                ),
                "sources": []
            }

        # 5. Prepare document context
        context = "\n\n".join(
            result["chunk_text"] for result in results
        )

        # 6. Generate answer using Groq
        answer = generate_answer(
            question=request.question,
            context=context
        )

        # 7. Return the answer
        return {
            "question": request.question,
            "answer": answer,
            "sources": results
        }

    except HTTPException:
        raise

    except Exception as error:
        print("PUBLIC CHAT ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not generate chatbot answer"
        )