def search_similar_chunks(
    supabase,
    organization_id: str,
    chatbot_id: str,
    query_embedding,
    match_count: int = 5
):
    response = supabase.rpc(
        "match_document_chunks",
        {
            "query_embedding": query_embedding.tolist(),
            "match_organization_id": organization_id,
            "match_chatbot_id": chatbot_id,
            "match_count": match_count
        }
    ).execute()

    return response.data