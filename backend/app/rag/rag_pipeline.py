"""
RAG Pipeline.

Coordinates retrieval, reranking, prompt construction,
and LLM answer generation.
"""

from app.rag.access_control import AccessScope
from app.rag.retriever import Retriever
from app.rag.reranker import Reranker
from app.rag.answer_generator import AnswerGenerator
from app.rag.prompt_templates import build_rag_messages


class RAGPipeline:
    """
    End-to-end Retrieval-Augmented Generation pipeline.

    Flow:
        User query
          -> Secure retrieval
          -> Reranking
          -> Prompt construction
          -> LLM answer generation
          -> Answer and source metadata
    """

    def __init__(
        self,
        retriever: Retriever,
        reranker: Reranker,
        answer_generator: AnswerGenerator,
        retrieval_limit: int = 10,
        top_k: int = 5,
        max_context_chars: int = 12000,
    ):
        if retrieval_limit <= 0:
            raise ValueError("Retrieval limit must be positive.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        if max_context_chars <= 0:
            raise ValueError("Context limit must be positive.")

        self.retriever = retriever
        self.reranker = reranker
        self.answer_generator = answer_generator

        self.retrieval_limit = retrieval_limit
        self.top_k = top_k
        self.max_context_chars = max_context_chars

    def run(
        self,
        query: str,
        access_scope: AccessScope,
        score_threshold: float | None = None,
    ) -> dict:
        """
        Execute the complete RAG workflow.

        Returns:
            {
                "answer": str,
                "sources": list,
                "retrieved_chunks": int
            }
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if not isinstance(access_scope, AccessScope):
            raise TypeError("A valid AccessScope is required.")

        # Step 1: Retrieve permission-filtered chunks.
        retrieved_chunks = self.retriever.retrieve(
            query=query.strip(),
            access_scope=access_scope,
            limit=self.retrieval_limit,
            score_threshold=score_threshold,
        )

        # Do not call the LLM when no relevant context exists.
        if not retrieved_chunks:
            return {
                "answer": (
                    "The available documents do not contain "
                    "enough information to answer this question."
                ),
                "sources": [],
                "retrieved_chunks": 0,
            }

        # Step 2: Rerank retrieved chunks.
        reranked_chunks = self.reranker.rerank(
            query=query.strip(),
            documents=retrieved_chunks,
            top_k=self.top_k,
        )

        if not reranked_chunks:
            return {
                "answer": (
                    "The available documents do not contain "
                    "enough information to answer this question."
                ),
                "sources": [],
                "retrieved_chunks": 0,
            }

        # Step 3: Construct grounded LLM messages.
        messages, sources = build_rag_messages(
            query=query.strip(),
            retrieved_chunks=reranked_chunks,
            max_context_chars=self.max_context_chars,
        )

        # Step 4: Generate the answer.
        answer = self.answer_generator.generate_answer(messages)

        return {
            "answer": answer,
            "sources": sources,
            "retrieved_chunks": len(reranked_chunks),
        }