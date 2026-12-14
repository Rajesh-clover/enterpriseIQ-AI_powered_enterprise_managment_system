from datetime import datetime, timezone

from sqlalchemy import (
    Integer,
    Text,
    ForeignKey,
    DateTime,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def utcnow():
    return datetime.now(timezone.utc)


class DocumentChunk(Base):

    __tablename__ = "document_chunks"

    # Primary key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Parent document ID
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Position of the chunk within the document
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)

    # Actual extracted chunk text
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Original document page number
    page_number: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    # Corresponding Qdrant point ID
    qdrant_point_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        unique=True
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow
    )

    # Relationship with Document
    document = relationship(
        "Document",
        back_populates="chunks"
    )