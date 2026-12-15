from rag.pdf_extractor import extract_text_from_pdf
from rag.chunker import split_text_into_chunks


def process_pdf(file_content: bytes) -> list[str]:

    # Step 1: Extract text from PDF
    extracted_text = extract_text_from_pdf(file_content)

    if not extracted_text.strip():
        raise ValueError("No readable text found in PDF")

    # Step 2: Split extracted text into chunks
    chunks = split_text_into_chunks(
        text=extracted_text,
        chunk_size=500,
        overlap=50
    )

    return chunks