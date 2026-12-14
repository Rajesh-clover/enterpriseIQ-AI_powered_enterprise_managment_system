from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form,
)
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database.session import get_db

from app.core.dependencies import require_authenticated_user
from app.models.user import User
from app.models.document import Document
from app.models.department import Department

from app.schemas.document import (
    DocumentResponse,
    DocumentUpdate,
)

from app.ingestion.file_validator import validate_upload

from app.ingestion.embedding_generator import EmbeddingGenerator
from app.vectorstore.vector_repository import VectorRepository
from app.ingestion.ingestion_pipeline import IngestionPipeline
from app.services.document_service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Document Management"]
)


# Initialize document processing components
embedding_generator = EmbeddingGenerator()
vector_repository = VectorRepository()

ingestion_pipeline = IngestionPipeline(
    embedding_generator=embedding_generator,
    vector_repository=vector_repository
)

document_service = DocumentService(
    ingestion_pipeline=ingestion_pipeline,
    vector_repository=vector_repository
)


# Helper function: Check document access
def check_document_access(
    document: Document,
    current_user: User
):
    # Admin can access all documents
    if current_user.role == "ADMIN":
        return

    # Employees can access documents from their department
    if document.department_id != current_user.department_id:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to access this document"
        )


# --------------------------------------------------
# 1. UPLOAD DOCUMENT
# --------------------------------------------------

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_name: str = Form(...),
    department_id: int | None = Form(default=None),

    current_user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db)
):
    # Employees must upload into their own department
    if current_user.role != "ADMIN":
        department_id = current_user.department_id

    if department_id is None:
        raise HTTPException(
            status_code=400,
            detail="Department ID is required"
        )

    # Check whether department exists
    department = db.get(Department, department_id)

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    # Validate uploaded file
    extension, file_content = await validate_upload(file)

    # Save document and process it
    document = document_service.create_document(
        db=db,
        file_content=file_content,
        extension=extension,
        file_name=file.filename,
        document_name=document_name,
        department_id=department_id,
        uploaded_by=current_user.id
    )

    return document


# --------------------------------------------------
# 2. GET ALL ACCESSIBLE DOCUMENTS
# --------------------------------------------------

@router.get("/", response_model=list[DocumentResponse])
def get_all_documents(
    current_user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db)
):
    query = select(Document)

    # Employees can see only their department's documents
    if current_user.role != "ADMIN":
        query = query.where(
            Document.department_id == current_user.department_id
        )

    documents = db.scalars(
        query.order_by(Document.created_at.desc())
    ).all()

    return documents


# --------------------------------------------------
# 3. GET DOCUMENT BY ID
# --------------------------------------------------

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    current_user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db)
):
    document = document_service.get_document(
        db=db,
        document_id=document_id
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    check_document_access(document, current_user)

    return document


# --------------------------------------------------
# 4. UPDATE DOCUMENT
# --------------------------------------------------

@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: int,
    document_data: DocumentUpdate,
    current_user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db)
):
    document = document_service.get_document(
        db=db,
        document_id=document_id
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    check_document_access(document, current_user)

    # Only admin or original uploader can update
    if (
        current_user.role != "ADMIN"
        and document.uploaded_by != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot update this document"
        )

    update_data = document_data.model_dump(exclude_unset=True)

    # Employees cannot move documents to another department
    if (
        current_user.role != "ADMIN"
        and "department_id" in update_data
        and update_data["department_id"] != current_user.department_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot change the document department"
        )

    # Check new department if department is being changed
    if update_data.get("department_id") is not None:
        department = db.get(
            Department,
            update_data["department_id"]
        )

        if department is None:
            raise HTTPException(
                status_code=404,
                detail="Department not found"
            )

    updated_document = document_service.update_document(
        db=db,
        document_id=document_id,
        update_data=update_data
    )

    return updated_document


# --------------------------------------------------
# 5. DELETE DOCUMENT
# --------------------------------------------------

@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db)
):
    document = document_service.get_document(
        db=db,
        document_id=document_id
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    check_document_access(document, current_user)

    # Only admin or original uploader can delete
    if (
        current_user.role != "ADMIN"
        and document.uploaded_by != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot delete this document"
        )

    document_service.delete_document(
        db=db,
        document_id=document_id
    )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }