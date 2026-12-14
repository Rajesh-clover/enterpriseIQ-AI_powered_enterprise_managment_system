from io import BytesIO

import fitz
from docx import Document


# Extract text from PDF
def extract_pdf(file_content: bytes) -> list[dict]:

    pages = []

    # Open PDF from memory
    with fitz.open(stream=file_content, filetype="pdf") as pdf:

        # Read each page
        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text")

            pages.append({
                "page_number": page_number,
                "text": text
            })

    return pages


# Extract text from DOCX
def extract_docx(file_content: bytes) -> list[dict]:

    # Open DOCX from memory
    document = Document(BytesIO(file_content))

    # Extract paragraph text
    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    return [{
        "page_number": None,
        "text": text
    }]


# Extract text from TXT
def extract_txt(file_content: bytes) -> list[dict]:

    # Decode bytes into readable text
    text = file_content.decode(
        "utf-8-sig",
        errors="replace"
    )

    return [{
        "page_number": None,
        "text": text
    }]