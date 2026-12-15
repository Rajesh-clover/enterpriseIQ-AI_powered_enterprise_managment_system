"""
RAG Retriever.

Converts user queries into embeddings and retrieves
relevant document chunks from Qdrant.
"""

from app.rag.access_control import AccessScope
from app.rag.embeddings import EmbeddingService


class Retriever:
    """
    Retrieves relevant document chunks using semantic search.

    Responsibilities:
    1. Validate the user query.
    2. Generate its embedding.
    3. Search Qdrant with the authenticated user's access scope.
    4. Return relevant chunks with source information.
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_repository,
    ):
        self.embedding_service = embedding_service
        self.vector_repository = vector_repository

    def retrieve(
        self,
        query: str,
        access_scope: AccessScope,
        limit: int = 5,
        score_threshold: float | None = None,
    ) -> list[dict]:
        """
        Retrieve relevant chunks for an authenticated user.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not isinstance(access_scope, AccessScope):
            raise TypeError("A valid AccessScope is required.")

        if limit <= 0:
            raise ValueError("Retrieval limit must be positive.")

        # Step 1: Generate query embedding.
        query_vector = self.embedding_service.embed_query(
            query.strip()
        )

        # Step 2: Search Qdrant.
        # Repository must enforce access filters before returning results.
        results = self.vector_repository.search(
            query_vector=query_vector,
            access_scope=access_scope,
            limit=limit,
            score_threshold=score_threshold,
        )

        # Step 3: Prepare retrieved chunks.
        retrieved_chunks = []

        for result in results:
            payload = result.payload or {}

            chunk_text = payload.get("chunk_text")

            if not isinstance(chunk_text, str) or not chunk_text.strip():
                continue

            retrieved_chunks.append({
                "text": chunk_text,
                "score": result.score,
                "point_id": str(result.id),
                "metadata": {
                    "document_id": payload.get("document_id"),
                    "document_name": payload.get("document_name"),
                    "department_id": payload.get("department_id"),
                    "page_number": payload.get("page_number"),
                    "chunk_index": payload.get("chunk_index"),
                },
            })

        return retrieved_chunks