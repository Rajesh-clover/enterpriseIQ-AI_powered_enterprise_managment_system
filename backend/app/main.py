"""
EnterpriseIQ FastAPI Application.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.base import Base
from app.database.session import engine

# Import models to register SQLAlchemy tables.
from app.models import (
    User,
    Department,
    Conversation,
    Message,
    Feedback,
)

from app.api.v1.router import api_router
from app.api.v1.endpoints import documents

from app.rag.factory import create_rag_pipeline


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# APPLICATION LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialize RAG services when the application starts
    and release resources when it shuts down.
    """

    logger.info("Starting EnterpriseIQ application.")

    # Initialize the complete RAG pipeline.
    rag_pipeline = create_rag_pipeline()

    # Store pipeline in FastAPI application state.
    app.state.rag_pipeline = rag_pipeline

    logger.info("RAG pipeline initialized successfully.")

    try:
        yield

    finally:
        logger.info("Shutting down EnterpriseIQ.")

        # Close the Qdrant client.
        qdrant_client = (
            rag_pipeline
            .retriever
            .vector_repository
            .client
        )

        qdrant_client.close()

        logger.info("EnterpriseIQ shutdown completed.")


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="EnterpriseIQ API",
    version="1.0.0",
    description=(
        "AI-powered enterprise knowledge management "
        "with permission-aware RAG."
    ),
    lifespan=lifespan,
)


# --------------------------------------------------
# API ROUTES
# --------------------------------------------------

# Authentication, users, departments, conversations,
# feedback and RAG chat.
app.include_router(
    api_router,
    prefix="/api/v1",
)

# Existing document-management endpoints.
app.include_router(
    documents.router,
    prefix="/api/v1",
)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/", tags=["Root"])
def root():
    return {
        "message": "EnterpriseIQ API running",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "ok",
    }