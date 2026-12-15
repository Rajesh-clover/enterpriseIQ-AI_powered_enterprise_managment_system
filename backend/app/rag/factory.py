"""
RAG Factory.

Creates and connects all components required by the RAG pipeline.
"""

import os

from app.vectorstore.vector_repository import VectorRepository
from app.rag.embeddings import EmbeddingService
from app.rag.retriever import Retriever
from app.rag.reranker import Reranker
from app.rag.answer_generator import AnswerGenerator
from app.rag.rag_pipeline import RAGPipeline


def create_rag_pipeline(
    vector_repository: VectorRepository | None = None,
    embedding_service: EmbeddingService | None = None,
    answer_generator: AnswerGenerator | None = None,
) -> RAGPipeline:
    """
    Initialize and connect the RAG components.

    Optional dependencies allow components to be replaced
    with mocks during testing.
    """

    # 1. Initialize Qdrant repository.
    if vector_repository is None:
        vector_repository = VectorRepository()

    # 2. Initialize Ollama embedding service.
    if embedding_service is None:
        embedding_service = EmbeddingService()

    # 3. Initialize secure retriever.
    retriever = Retriever(
        embedding_service=embedding_service,
        vector_repository=vector_repository,
    )

    # 4. Initialize reranker.
    reranker = Reranker()

    # 5. Initialize LLM answer generator.
    chat_model = os.getenv(
        "OLLAMA_CHAT_MODEL",
        "qwen2.5:3b",
    )

    ollama_url = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    )

    if answer_generator is None:
        answer_generator = AnswerGenerator(
            model_name=chat_model,
            base_url=ollama_url,
        )

    # 6. Assemble the complete RAG pipeline.
    return RAGPipeline(
        retriever=retriever,
        reranker=reranker,
        answer_generator=answer_generator,
        retrieval_limit=10,
        top_k=5,
        max_context_chars=12000,
    )