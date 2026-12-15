"""
RAG Embedding Service.

Provides query and document embedding generation
using the existing Ollama embedding integration.
"""

import math

from app.ingestion.embedding_generator import EmbeddingGenerator


class EmbeddingService:
    """
    Handles embedding generation for the RAG pipeline.

    Uses the existing Ollama EmbeddingGenerator rather
    than creating a separate HTTP integration.
    """

    def __init__(
        self,
        embedding_generator: EmbeddingGenerator | None = None,
    ):
        self.embedding_generator = (
            embedding_generator or EmbeddingGenerator()
        )

    def embed_query(self, text: str) -> list[float]:
        """
        Generate an embedding for a single user query.
        """

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Query text cannot be empty.")

        embeddings = self.embedding_generator.generate_embeddings(
            [text.strip()]
        )

        self._validate_embeddings(embeddings, expected_count=1)

        return embeddings[0]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple document chunks.
        """

        if not texts:
            return []

        for index, text in enumerate(texts):
            if not isinstance(text, str) or not text.strip():
                raise ValueError(
                    f"Document text at index {index} is empty."
                )

        normalized_texts = [text.strip() for text in texts]

        embeddings = self.embedding_generator.generate_embeddings(
            normalized_texts
        )

        self._validate_embeddings(
            embeddings,
            expected_count=len(normalized_texts),
        )

        return embeddings

    @staticmethod
    def _validate_embeddings(
        embeddings: list[list[float]],
        expected_count: int,
    ) -> None:
        """
        Validate embedding count, dimensions and numerical values.
        """

        if len(embeddings) != expected_count:
            raise ValueError(
                "Embedding count does not match input text count."
            )

        if not embeddings:
            return

        dimension = len(embeddings[0])

        if dimension == 0:
            raise ValueError("Embedding vectors cannot be empty.")

        for index, vector in enumerate(embeddings):

            if len(vector) != dimension:
                raise ValueError(
                    "Embedding dimensions are inconsistent."
                )

            for value in vector:

                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                ):
                    raise ValueError(
                        f"Invalid embedding value at vector {index}."
                    )