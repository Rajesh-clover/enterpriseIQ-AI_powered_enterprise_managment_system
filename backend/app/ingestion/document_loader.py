from app.ingestion.text_extractor import (
    extract_pdf,
    extract_docx,
    extract_txt
)


def load_document(file_content: bytes, extension: str) -> list[dict]:
    """
    Load a document and extract its text
    based on the file extension.
    """

    # Map file extensions to extraction functions
    extractors = {
        ".pdf": extract_pdf,
        ".docx": extract_docx,
        ".txt": extract_txt
    }

    # Find the correct extraction function
    extractor = extractors.get(extension.lower())

    # Check supported file format
    if extractor is None:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    # Extract text from document
    pages = extractor(file_content)

    # Check whether document contains readable text
    if not any(page["text"].strip() for page in pages):
        raise ValueError(
            "No readable text found in the document. "
            "Scanned PDFs may require OCR."
        )

    return pages