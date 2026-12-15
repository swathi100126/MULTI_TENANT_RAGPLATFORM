from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.chat import ChatQueryRequest
from backend.dependencies import get_authenticated_database

from rag.retriever import retrieve_relevant_chunks
from rag.llm_generator import generate_answer

router = APIRouter()


@router.post("/chat/ask")
def ask_chatbot(
    request: ChatQueryRequest,
    supabase=Depends(get_authenticated_database)
):
    try:
        # Step 1: Retrieve relevant document chunks
        results = retrieve_relevant_chunks(
            supabase=supabase,
            organization_id=request.organization_id,
            chatbot_id=request.chatbot_id,
            question=request.question,
            match_count=5
        )

        if not results:
            return {
                "answer": "I could not find relevant information in the uploaded documents.",
                "sources": []
            }

        # Step 2: Prepare document context
        context = "\n\n".join(
            result["chunk_text"] for result in results
        )

        # Step 3: Generate answer using Groq
        answer = generate_answer(
            question=request.question,
            context=context
        )

        return {
            "question": request.question,
            "answer": answer,
            "sources": results
        }

    except Exception as error:
        print("CHAT ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Could not generate chatbot answer"
        )