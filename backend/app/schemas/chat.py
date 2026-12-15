"""
Chat API schemas.

Defines request and response structures for RAG conversations.
"""

from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    """Request sent by the user to the RAG chat endpoint."""

    question: str = Field(
        min_length=1,
        max_length=5000,
        description="Question asked by the user.",
    )

    conversation_id: int | None = Field(
        default=None,
        gt=0,
        description="Existing conversation ID, if continuing a conversation.",
    )


class SourceResponse(BaseModel):
    """Document source information returned with an answer."""

    source_id: str
    document_id: int | None = None
    document_name: str | None = None
    department_id: int | None = None
    page_number: int | None = None
    chunk_index: int | None = None
    score: float | None = None


class ChatResponse(BaseModel):
    """Response returned by the RAG chat endpoint."""

    conversation_id: int
    answer: str
    sources: list[SourceResponse] = Field(default_factory=list)
    retrieved_chunks: int = 0

    model_config = ConfigDict(from_attributes=True)