def split_into_chunks(
    text: str,
    chunk_size: int = 800,
    overlap: int = 120
) -> list[str]:

    """
    Divide large text into smaller chunks.

    chunk_size = Maximum number of characters in a chunk.
    overlap = Number of characters repeated between chunks.
    """

    # Validate chunk settings
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "chunk_size must be positive and overlap must be "
            "between 0 and chunk_size."
        )

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):

        # Calculate the ending position
        end = min(start + chunk_size, len(text))

        # Prefer ending at a word or sentence boundary
        if end < len(text):

            boundary = max(
                text.rfind("\n", start, end),
                text.rfind(". ", start, end),
                text.rfind(" ", start, end)
            )

            if boundary > start + chunk_size // 2:
                end = boundary + 1

        # Extract the chunk
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # Stop if the complete text is processed
        if end >= len(text):
            break

        # Move forward while keeping some overlapping text
        start = max(end - overlap, start + 1)

    return chunks


def chunk_pages(
    pages: list[dict],
    chunk_size: int = 800,
    overlap: int = 120
) -> list[dict]:

    """
    Divide extracted document pages into chunks
    while preserving page numbers.
    """

    result = []

    for page in pages:

        text = page["text"]

        chunks = split_into_chunks(
            text,
            chunk_size,
            overlap
        )

        for chunk in chunks:

            result.append({
                "text": chunk,
                "page_number": page.get("page_number")
            })

    return result