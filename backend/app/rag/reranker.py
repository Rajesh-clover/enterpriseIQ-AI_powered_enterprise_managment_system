"""
RAG Reranker.

Improves the ordering of retrieved document chunks by
combining semantic ranking and lexical relevance.
"""

import math
import re
from collections import Counter


class Reranker:
    """
    Combines semantic and lexical rankings using RRF.

    Semantic ranking:
        Original order returned by Qdrant.

    Lexical ranking:
        Keyword relevance between the query and chunks.

    Final ranking:
        Reciprocal Rank Fusion.
    """

    def __init__(self, rrf_constant: int = 60):
        if rrf_constant <= 0:
            raise ValueError("RRF constant must be positive.")

        self.rrf_constant = rrf_constant

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Convert text into normalized word tokens."""

        return re.findall(r"\b[a-z0-9]+\b", text.lower())

    @staticmethod
    def _calculate_lexical_scores(
        query: str,
        documents: list[dict],
    ) -> list[float]:
        """
        Calculate BM25-style lexical relevance scores
        across the retrieved candidate documents.
        """

        query_tokens = Reranker._tokenize(query)

        if not query_tokens:
            return [0.0] * len(documents)

        tokenized_documents = [
            Reranker._tokenize(document.get("text", ""))
            for document in documents
        ]

        document_count = len(documents)

        average_length = (
            sum(map(len, tokenized_documents)) / document_count
            if document_count
            else 0
        )

        if average_length == 0:
            return [0.0] * document_count

        document_frequency = Counter()

        for tokens in tokenized_documents:
            document_frequency.update(set(tokens))

        scores = []

        k1 = 1.5
        b = 0.75

        query_frequency = Counter(query_tokens)

        for tokens in tokenized_documents:

            term_frequency = Counter(tokens)
            document_length = len(tokens)

            score = 0.0

            for term, query_count in query_frequency.items():

                frequency = term_frequency.get(term, 0)

                if frequency == 0:
                    continue

                doc_frequency = document_frequency[term]

                inverse_document_frequency = math.log(
                    1
                    + (
                        document_count - doc_frequency + 0.5
                    ) / (
                        doc_frequency + 0.5
                    )
                )

                denominator = frequency + k1 * (
                    1 - b + b * document_length / average_length
                )

                term_score = inverse_document_frequency * (
                    frequency * (k1 + 1) / denominator
                )

                score += term_score * query_count

            scores.append(score)

        return scores

    def rerank(
        self,
        query: str,
        documents: list[dict],
        top_k: int | None = None,
    ) -> list[dict]:
        """
        Rerank retrieved chunks using Reciprocal Rank Fusion.

        Args:
            query: Original user query.
            documents: Chunks returned by the retriever.
            top_k: Maximum number of chunks to return.

        Returns:
            Reranked chunks with lexical and fusion scores.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if not documents:
            return []

        if top_k is not None and top_k <= 0:
            raise ValueError("top_k must be positive.")

        if not all(isinstance(document, dict) for document in documents):
            raise TypeError("Every document must be a dictionary.")

        valid_documents = [
            (index, document)
            for index, document in enumerate(documents)
            if isinstance(document.get("text"), str)
            and document["text"].strip()
        ]

        if not valid_documents:
            return []

        original_documents = [
            document for _, document in valid_documents
        ]

        lexical_scores = self._calculate_lexical_scores(
            query.strip(),
            original_documents,
        )

        # Original order represents semantic ranking from Qdrant.
        semantic_ranks = {
            original_index: rank
            for rank, (original_index, _) in enumerate(
                valid_documents,
                start=1,
            )
        }

        # Sort by lexical relevance.
        lexical_order = sorted(
            range(len(valid_documents)),
            key=lambda index: (
                -lexical_scores[index],
                index,
            ),
        )

        lexical_ranks = {
            index: rank
            for rank, index in enumerate(
                lexical_order,
                start=1,
            )
        }

        reranked_documents = []

        for index, (original_index, document) in enumerate(
            valid_documents
        ):

            semantic_rank = semantic_ranks[original_index]
            lexical_rank = lexical_ranks[index]

            semantic_component = 1 / (
                self.rrf_constant + semantic_rank
            )

            lexical_component = (
                1 / (self.rrf_constant + lexical_rank)
                if lexical_scores[index] > 0
                else 0.0
            )

            fusion_score = (
                semantic_component + lexical_component
            )

            result = dict(document)

            result["semantic_rank"] = semantic_rank
            result["lexical_score"] = lexical_scores[index]
            result["rerank_score"] = fusion_score

            reranked_documents.append(result)

        reranked_documents.sort(
            key=lambda item: item["rerank_score"],
            reverse=True,
        )

        if top_k is not None:
            reranked_documents = reranked_documents[:top_k]

        return reranked_documents