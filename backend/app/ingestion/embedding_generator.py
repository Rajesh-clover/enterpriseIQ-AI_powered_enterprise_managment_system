import httpx


class EmbeddingGenerator:

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model_name: str = "qwen3-embedding:0.6b"
    ):

        self.base_url = base_url.rstrip("/")
        self.model_name = model_name

    def generate_embeddings(
        self,
        texts: list[str]
    ) -> list[list[float]]:

        """
        Convert a list of text chunks into embeddings.
        """

        if not texts:
            return []

        # Send text to Ollama embedding API
        response = httpx.post(
            f"{self.base_url}/api/embed",
            json={
                "model": self.model_name,
                "input": texts
            },
            timeout=120.0
        )

        # Check API response
        response.raise_for_status()

        # Extract embeddings from response
        result = response.json()

        embeddings = result["embeddings"]

        # Validate returned embedding count
        if len(embeddings) != len(texts):
            raise ValueError(
                "Embedding count does not match input text count."
            )

        return embeddings