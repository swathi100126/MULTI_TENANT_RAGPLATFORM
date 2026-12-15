from rag.document_processor import process_pdf
from rag.embedding_generator import generate_embeddings


def ingest_pdf(file_content: bytes):

    # Step 1: Extract text and split it into chunks
    chunks = process_pdf(file_content)

    # Step 2: Generate embeddings for all chunks
    embeddings = generate_embeddings(chunks)

    # Step 3: Return both chunks and embeddings
    return {
        "chunks": chunks,
        "embeddings": embeddings
    }