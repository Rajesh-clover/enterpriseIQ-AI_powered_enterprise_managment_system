from uuid import uuid4

from qdrant_client import QdrantClient, models


class VectorRepository:

    def __init__(
        self,
        url: str = "http://localhost:6333",
        collection_name: str = "enterprise_documents"
    ):

        # Connect to Qdrant
        self.client = QdrantClient(url=url)

        # Collection where document vectors are stored
        self.collection_name = collection_name

    def create_collection(self, vector_size: int):

        """
        Create a Qdrant collection if it does not exist.
        """

        if not self.client.collection_exists(
            collection_name=self.collection_name
        ):

            self.client.create_collection(
                collection_name=self.collection_name,

                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                )
            )

    def store_vectors(
        self,
        document_id: int,
        chunks: list[dict],
        embeddings: list[list[float]],
        document_name: str,
        department_id: int
    ) -> list[str]:

        """
        Store document chunks and their embeddings in Qdrant.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match."
            )

        if not embeddings:
            return []

        # Create collection using embedding dimension
        vector_size = len(embeddings[0])

        self.create_collection(vector_size)

        point_ids = []

        points = []

        # Prepare Qdrant points
        for chunk, embedding in zip(chunks, embeddings):

            point_id = str(uuid4())

            point_ids.append(point_id)

            points.append(
                models.PointStruct(

                    id=point_id,

                    vector=embedding,

                    payload={

                        "document_id": document_id,

                        "department_id": department_id,

                        "document_name": document_name,

                        "page_number": chunk.get("page_number"),

                        "chunk_text": chunk["text"]

                    }
                )
            )

        # Insert vectors into Qdrant
        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True
        )

        return point_ids

    def delete_document_vectors(self, document_id: int):

        """
        Delete all vectors belonging to a document.
        """

        self.client.delete(

            collection_name=self.collection_name,

            points_selector=models.FilterSelector(

                filter=models.Filter(

                    must=[

                        models.FieldCondition(

                            key="document_id",

                            match=models.MatchValue(
                                value=document_id
                            )

                        )

                    ]

                )

            ),

            wait=True
        )