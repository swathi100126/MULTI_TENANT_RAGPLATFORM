from pypdf import PdfReader
from io import BytesIO


def extract_text_from_pdf(file_content: bytes) -> str:

    # Convert uploaded bytes into a readable PDF object
    pdf_file = BytesIO(file_content)

    reader = PdfReader(pdf_file)

    extracted_text = ""

    # Read every page
    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text() or ""

        extracted_text += f"\n\n--- Page {page_number} ---\n"
        extracted_text += page_text

    return extracted_text