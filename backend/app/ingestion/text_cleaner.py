import re


def clean_text(text: str) -> str:
    """
    Clean extracted document text.
    """

    # Remove null characters
    text = text.replace("\x00", " ")

    # Standardize line breaks
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove spaces from beginning and end
    text = text.strip()

    return text