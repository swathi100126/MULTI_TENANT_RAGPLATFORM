from rag.embedding_generator import generate_embeddings
from database.vector_search import search_similar_chunks


def retrieve_relevant_chunks(
    supabase,
    organization_id: str,
    chatbot_id: str,
    question: str,
    match_count: int = 5
):
    # 1. Convert the question into an embedding
    query_embedding = generate_embeddings([question])[0]

    # 2. Search for relevant document chunks
    results = search_similar_chunks(
        supabase=supabase,
        organization_id=organization_id,
        chatbot_id=chatbot_id,
        query_embedding=query_embedding,
        match_count=match_count
    )

    return results