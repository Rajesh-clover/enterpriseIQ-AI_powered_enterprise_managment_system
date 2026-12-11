from fastapi import UploadFile, HTTPException

# Allowed file extensions
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

# Maximum file size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024


def validate_filename(filename: str) -> str:

    # Check whether filename exists
    if not filename or "." not in filename:
        raise HTTPException(
            status_code=400,
            detail="File extension is required."
        )

    # Extract file extension
    extension = "." + filename.rsplit(".", 1)[-1].lower()

    # Check allowed extensions
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Only PDF, DOCX and TXT files are allowed."
        )

    return extension


async def validate_upload(file: UploadFile):

    # Validate file extension
    extension = validate_filename(file.filename or "")

    # Read uploaded file
    content = await file.read()

    # Check empty file
    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # Check file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size allowed is 10 MB."
        )

    # Reset file pointer
    await file.seek(0)

    return extension, content