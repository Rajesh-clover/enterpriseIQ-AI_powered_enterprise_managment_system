from app.ingestion.document_loader import load_document
from app.ingestion.text_cleaner import clean_text
from app.ingestion.chunker import chunk_pages


class IngestionPipeline:

    def __init__(self, embedding_generator, vector_repository):
        # Initialize embedding and Qdrant services
        self.embedding_generator = embedding_generator
        self.vector_repository = vector_repository

    def process(
        self,
        file_content: bytes,
        extension: str,
        document_id: int,
        document_name: str,
        department_id: int
    ) -> list[dict]:

        # Step 1: Extract text from the uploaded document
        pages = load_document(file_content, extension)

        # Step 2: Clean the extracted text
        for page in pages:
            page["text"] = clean_text(page["text"])

        # Step 3: Divide the text into smaller chunks
        chunks = chunk_pages(
            pages,
            chunk_size=800,
            overlap=120
        )

        if not chunks:
            raise ValueError("No text chunks were generated.")

        # Step 4: Generate embeddings for all chunks
        texts = [chunk["text"] for chunk in chunks]

        embeddings = self.embedding_generator.generate_embeddings(texts)

        if len(embeddings) != len(chunks):
            raise ValueError(
                "Number of embeddings does not match number of chunks."
            )

        # Step 5: Store embeddings and chunk information in Qdrant
        point_ids = self.vector_repository.store_vectors(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings,
            document_name=document_name,
            department_id=department_id
        )

        # Step 6: Attach Qdrant point IDs to the chunk information
        for chunk, point_id in zip(chunks, point_ids):
            chunk["qdrant_point_id"] = point_id

        return chunks