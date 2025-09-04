"""
Yandex Embedder Example.

This script demonstrates how to use the YandexEmbedder class to generate embeddings
and perform vector search. It showcases the difference between document and query
models, and implements a simple cosine similarity search.

The script performs the following:
1. Generates embeddings for sample documents using the document model
2. Generates a query embedding using the query model
3. Performs vector search using cosine similarity to find the most relevant documents
4. Demonstrates proper usage of the YandexEmbedder class

Prerequisites:
- Yandex Cloud account with foundation models access
- Environment variables configured in settings
- Required Python packages: numpy, asyncio

Usage:
    cd backend
    uv run python scripts/yandex_embedder_openai_example.py

Expected output:
    INFO messages showing the most relevant documents and their cosine distances
    Example: "Document: Dogs are loyal pets., Cosine Distance: 0.1234"

Technical Details:
- Uses 256-dimensional embeddings (Yandex standard)
- Implements memory-action aware model selection (doc vs query models)
- Uses YandexEmbedder class for proper abstraction and error handling
"""

import asyncio
import sys

import numpy as np

# Add current directory to Python path for local imports
sys.path.insert(0, ".")

from ai.embeddings.yandex import YandexEmbedder
from core.logging import setup_logger
from core.settings import settings


def get_trimmed_text(text: str) -> str:
    r"""
    Preprocess text by normalizing whitespace.

    This function removes extra whitespace, newlines, and tabs from the input text,
    ensuring consistent embedding results regardless of text formatting.

    Args:
        text (str): Raw input text that may contain formatting

    Returns:
        str: Normalized text with consistent whitespace

    Example:
        >>> get_trimmed_text("Hello\n\nworld   with\ttabs")
        'Hello world with tabs'
    """
    return " ".join(text.split())


async def main():
    """
    Main demonstration function for YandexEmbedder class.

    This function showcases:
    1. Usage of YandexEmbedder class for embedding generation
    2. Memory-action aware model selection (document vs query models)
    3. Vector search implementation using cosine similarity
    4. Proper error handling and logging

    The example uses simple animal-related documents to demonstrate
    semantic search capabilities of Yandex embeddings.
    """
    # Initialize structured logging
    logger = await setup_logger(__name__)

    # Initialize YandexEmbedder
    embedder = YandexEmbedder()

    # Sample documents for embedding and search demonstration
    documents = [
        "The cat sat on the mat.",
        "Dogs are loyal pets.",
        "Python is a programming language.",
        "Machine learning is fascinating.",
    ]

    # Phase 1: Generate document embeddings using YandexEmbedder
    # This uses the document model optimized for indexing and storage
    await logger.info("Generating document embeddings...")
    doc_embeddings = []

    for doc in documents:
        # Generate embedding using YandexEmbedder (handles text normalization internally)
        embedding = embedder.embed(doc, memory_action="add")
        doc_embeddings.append(embedding)

    # Convert to numpy array for efficient vector operations
    doc_embeddings = np.array(doc_embeddings)
    await logger.info(f"Generated embeddings for {len(documents)} documents")

    def vector_search(
        query: str,
        doc_embeddings: np.ndarray,
        documents: list,
        top_k: int = 1,
    ) -> list[tuple[str, float]]:
        """
        Perform vector search using cosine similarity.

        This function demonstrates how to:
        1. Generate query embeddings using YandexEmbedder
        2. Calculate cosine similarities between query and document embeddings
        3. Return the most relevant documents

        Args:
            query (str): Search query text
            doc_embeddings (np.ndarray): Pre-computed document embeddings
            documents (list): Original document texts
            top_k (int): Number of top results to return

        Returns:
            list: List of tuples (document_text, cosine_distance) for top_k results
        """
        # Phase 2: Generate query embedding using YandexEmbedder
        # This uses the query model optimized for search and retrieval
        query_embedding = embedder.embed(query, memory_action="search")
        query_embedding = np.array(query_embedding)

        # Phase 3: Calculate cosine similarities
        # Cosine similarity measures the angle between vectors
        # Higher similarity = smaller angle = more relevant document
        similarities = []
        for doc_emb in doc_embeddings:
            # Calculate dot product
            dot_product = np.dot(query_embedding, doc_emb)

            # Calculate vector magnitudes (L2 norms)
            norm_query = np.linalg.norm(query_embedding)
            norm_doc = np.linalg.norm(doc_emb)

            # Cosine similarity = dot_product / (norm_query * norm_doc)
            similarity = dot_product / (norm_query * norm_doc)
            similarities.append(similarity)

        similarities = np.array(similarities)

        # Convert similarity to distance (cosine distance = 1 - similarity)
        # Lower distance = higher similarity = more relevant
        distances = 1 - similarities

        # Get indices of top_k smallest distances (most similar)
        top_indices = np.argsort(distances)[:top_k]

        # Return results as (document, distance) tuples
        results = [(documents[i], distances[i]) for i in top_indices]
        return results

    # Phase 4: Perform example search
    query = "Tell me about animals."
    await logger.info(f"Performing search for query: '{query}'")

    # Search for top 2 most relevant documents
    results = vector_search(query, doc_embeddings, documents, top_k=2)

    # Display results
    await logger.info("Search results:")
    for i, (doc, distance) in enumerate(results, 1):
        await logger.info(f"#{i} - Document: {doc}, Cosine Distance: {distance:.4f}")

    # Clean shutdown of logging system
    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
