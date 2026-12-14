from datetime import datetime, timezone

from sqlalchemy import String, Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def utcnow():
    return datetime.now(timezone.utc)


class Document(Base):

    __tablename__ = "documents"

    # Primary key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Document information
    document_name: Mapped[str] = mapped_column(String(255))
    file_name: Mapped[str] = mapped_column(String(255))
    file_type: Mapped[str] = mapped_column(String(20))
    file_size: Mapped[int] = mapped_column(Integer)

    # Original uploaded file location
    file_path: Mapped[str] = mapped_column(Text)

    # Document processing status
    status: Mapped[str] = mapped_column(
        String(30),
        default="pending"
    )

    # Department foreign key
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"),
        index=True
    )

    # User who uploaded the document
    uploaded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow
    )

    # Relationships
    department = relationship("Department")

    uploader = relationship("User")

    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )