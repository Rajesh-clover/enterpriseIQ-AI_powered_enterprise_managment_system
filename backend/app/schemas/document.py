from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Base schema for common document information
class DocumentBase(BaseModel):

    document_name: str = Field(
        min_length=1,
        max_length=255
    )

    department_id: int


# Schema for document upload information
class DocumentCreate(DocumentBase):

    file_name: str
    file_type: str
    file_size: int


# Schema for updating document information
class DocumentUpdate(BaseModel):

    document_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    department_id: int | None = None


# Schema for returning document information
class DocumentResponse(DocumentBase):

    id: int
    file_name: str
    file_type: str
    file_size: int
    status: str
    uploaded_by: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Schema for document chunk information
class DocumentChunkResponse(BaseModel):

    id: int
    document_id: int
    chunk_index: int
    chunk_text: str
    page_number: int | None
    qdrant_point_id: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)