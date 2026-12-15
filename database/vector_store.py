def store_document_chunks(
    supabase,
    organization_id: str,
    chatbot_id: str,
    document_id: str,
    chunks: list[str],
    embeddings
):
    records = []

    for chunk, embedding in zip(chunks, embeddings):
        records.append({
            "organization_id": organization_id,
            "chatbot_id": chatbot_id,
            "document_id": document_id,
            "chunk_text": chunk,
            "embedding": embedding.tolist()
        })

    if not records:
        return []

    response = (
        supabase.table("document_chunks")
        .insert(records)
        .execute()
    )

    return response.data