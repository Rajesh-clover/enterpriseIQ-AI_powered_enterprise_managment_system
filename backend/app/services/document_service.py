from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.ingestion.ingestion_pipeline import IngestionPipeline


# Folder to store original uploaded documents
UPLOAD_DIR = Path("uploads/documents")


class DocumentService:

    def __init__(self, ingestion_pipeline, vector_repository):

        self.ingestion_pipeline = ingestion_pipeline
        self.vector_repository = vector_repository

    # -----------------------------------------
    # 1. CREATE AND PROCESS DOCUMENT
    # -----------------------------------------

    def create_document(
        self,
        db: Session,
        file_content: bytes,
        extension: str,
        file_name: str,
        document_name: str,
        department_id: int,
        uploaded_by: int
    ):

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        # Generate a unique filename
        unique_filename = f"{uuid4()}{extension}"

        file_path = UPLOAD_DIR / unique_filename

        # Save original uploaded file
        file_path.write_bytes(file_content)

        # Create document record in PostgreSQL
        document = Document(
            document_name=document_name,
            file_name=file_name,
            file_type=extension,
            file_size=len(file_content),
            file_path=str(file_path),
            department_id=department_id,
            uploaded_by=uploaded_by,
            status="pending"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        try:

            # Update status
            document.status = "processing"
            db.commit()

            # Process document using ingestion pipeline
            chunks = self.ingestion_pipeline.process(
                file_content=file_content,
                extension=extension,
                document_id=document.id,
                document_name=document.document_name,
                department_id=document.department_id
            )

            # Save chunk metadata in PostgreSQL
            for index, chunk in enumerate(chunks):

                document_chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    chunk_text=chunk["text"],
                    page_number=chunk["page_number"],
                    qdrant_point_id=chunk["qdrant_point_id"]
                )

                db.add(document_chunk)

            # Mark document as completed
            document.status = "completed"

            db.commit()
            db.refresh(document)

            return document

        except Exception:

            db.rollback()

            # Remove any partially stored Qdrant vectors
            try:
                self.vector_repository.delete_document_vectors(
                    document.id
                )
            except Exception:
                pass

            # Mark document as failed
            failed_document = db.get(Document, document.id)

            if failed_document:
                failed_document.status = "failed"
                db.commit()

            raise

    # -----------------------------------------
    # 2. GET DOCUMENT BY ID
    # -----------------------------------------

    def get_document(self, db: Session, document_id: int):

        return db.query(Document).filter(
            Document.id == document_id
        ).first()

    # -----------------------------------------
    # 3. GET ALL DOCUMENTS
    # -----------------------------------------

    def get_all_documents(self, db: Session):

        return db.query(Document).order_by(
            Document.created_at.desc()
        ).all()

    # -----------------------------------------
    # 4. UPDATE DOCUMENT INFORMATION
    # -----------------------------------------

    def update_document(
        self,
        db: Session,
        document_id: int,
        document_name: str = None,
        department_id: int = None
    ):

        document = self.get_document(db, document_id)

        if not document:
            return None

        if document_name is not None:
            document.document_name = document_name

        if department_id is not None:
            document.department_id = department_id

        db.commit()
        db.refresh(document)

        return document

    # -----------------------------------------
    # 5. DELETE DOCUMENT
    # -----------------------------------------

    def delete_document(self, db: Session, document_id: int):

        document = self.get_document(db, document_id)

        if not document:
            return False

        # Delete associated vectors from Qdrant
        self.vector_repository.delete_document_vectors(
            document_id
        )

        # Delete original uploaded file
        file_path = Path(document.file_path)

        if file_path.exists():
            file_path.unlink()

        # Delete PostgreSQL document record
        # DocumentChunk records are deleted through ORM cascade
        db.delete(document)
        db.commit()

        return True