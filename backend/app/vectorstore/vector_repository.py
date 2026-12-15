"""
Qdrant Vector Repository.

Responsibilities:
1. Create and manage Qdrant collections.
2. Store document chunks and embeddings.
3. Perform permission-aware semantic search.
4. Delete vectors associated with documents.
"""

import math
from uuid import uuid4

from qdrant_client import QdrantClient, models

from app.rag.access_control import (
    AccessScope,
    build_access_filter,
)


class VectorRepository:
    """Handles document vector storage and retrieval in Qdrant."""

    def __init__(
        self,
        url: str = "http://localhost:6333",
        collection_name: str = "enterprise_documents",
        client: QdrantClient | None = None,
    ):
        self.client = client or QdrantClient(url=url)
        self.collection_name = collection_name

    # --------------------------------------------------
    # 1. CREATE COLLECTION
    # --------------------------------------------------

    def create_collection(self, vector_size: int) -> None:
        """Create collection and payload indexes if necessary."""

        if vector_size <= 0:
            raise ValueError("Vector dimension must be positive.")

        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )

        # Check existing payload indexes.
        collection = self.client.get_collection(
            self.collection_name
        )

        payload_schema = collection.payload_schema or {}

        required_indexes = {
            "department_id": models.PayloadSchemaType.INTEGER,
            "document_id": models.PayloadSchemaType.INTEGER,
        }

        for field_name, field_schema in required_indexes.items():

            if field_name not in payload_schema:
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name=field_name,
                    field_schema=field_schema,
                    wait=True,
                )

    # --------------------------------------------------
    # 2. VALIDATE EMBEDDINGS
    # --------------------------------------------------

    @staticmethod
    def validate_embeddings(
        embeddings: list[list[float]],
    ) -> int:
        """Validate embedding count, dimensions and numerical values."""

        if not embeddings:
            raise ValueError("Embeddings cannot be empty.")

        vector_size = len(embeddings[0])

        if vector_size == 0:
            raise ValueError("Embedding vectors cannot be empty.")

        for index, vector in enumerate(embeddings):

            if len(vector) != vector_size:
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
                        f"Invalid embedding value in vector {index}."
                    )

        return vector_size

    # --------------------------------------------------
    # 3. STORE DOCUMENT VECTORS
    # --------------------------------------------------

    def store_vectors(
        self,
        document_id: int,
        chunks: list[dict],
        embeddings: list[list[float]],
        document_name: str,
        department_id: int,
    ) -> list[str]:
        """
        Store document chunks and embeddings in Qdrant.

        Every vector contains document and department metadata.
        """

        if document_id <= 0 or department_id <= 0:
            raise ValueError(
                "Document ID and department ID must be positive."
            )

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match."
            )

        if not chunks:
            return []

        # Validate embedding dimensions.
        vector_size = self.validate_embeddings(embeddings)

        # Ensure Qdrant collection exists.
        self.create_collection(vector_size)

        points = []
        point_ids = []

        # Prepare Qdrant points.
        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):

            chunk_text = chunk.get("text")

            if (
                not isinstance(chunk_text, str)
                or not chunk_text.strip()
            ):
                raise ValueError(
                    f"Invalid chunk text at index {index}."
                )

            point_id = str(uuid4())
            point_ids.append(point_id)

            point = models.PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "department_id": department_id,
                    "document_name": document_name,
                    "chunk_index": index,
                    "page_number": chunk.get("page_number"),
                    "chunk_text": chunk_text,
                },
            )

            points.append(point)

        # Insert vectors into Qdrant.
        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True,
        )

        return point_ids

    # --------------------------------------------------
    # 4. PERMISSION-AWARE SEMANTIC SEARCH
    # --------------------------------------------------

    def search(
        self,
        query_vector: list[float],
        access_scope: AccessScope,
        limit: int = 5,
        score_threshold: float | None = None,
    ) -> list:
        """
        Search document vectors with access-control filtering.

        ADMIN:
            Can search documents across all departments.

        EMPLOYEE:
            Can search only documents belonging to their department.

        Employee without department:
            Access denied.
        """

        if not query_vector:
            raise ValueError("Query vector cannot be empty.")

        if limit <= 0:
            raise ValueError("Search limit must be positive.")

        # Validate query vector values.
        for value in query_vector:

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError("Query vector contains invalid values.")

        if not isinstance(access_scope, AccessScope):
            raise TypeError("A valid AccessScope is required.")

        # Build permissions before executing the Qdrant query.
        query_filter = build_access_filter(access_scope)

        # Return empty results if the collection does not exist.
        if not self.client.collection_exists(
            self.collection_name
        ):
            return []

        # Use query_points instead of the removed search() API.
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
            score_threshold=score_threshold,
        )

        return response.points

    # --------------------------------------------------
    # 5. DELETE DOCUMENT VECTORS
    # --------------------------------------------------

    def delete_document_vectors(
        self,
        document_id: int,
    ) -> None:
        """Delete all Qdrant vectors belonging to a document."""

        if document_id <= 0:
            raise ValueError("Document ID must be positive.")

        if not self.client.collection_exists(
            self.collection_name
        ):
            return

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(
                                value=document_id
                            ),
                        )
                    ]
                )
            ),
            wait=True,
        )

    # --------------------------------------------------
    # 6. CLOSE CONNECTION
    # --------------------------------------------------

    def close(self) -> None:
        """Close the Qdrant client connection."""

        self.client.close()