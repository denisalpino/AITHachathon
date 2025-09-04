import asyncio
import sys
import numpy as np
import openai

sys.path.insert(0, ".")

from core.settings import settings
from core.logging import setup_logger


def get_trimmed_text(text):
    return " ".join(text.split())


async def main():
    logger = await setup_logger(__name__)

    # Initialize OpenAI client with Yandex settings
    client = openai.OpenAI(
        api_key=settings.yandex_embedder.api_key,
        base_url=settings.yandex_embedder.base_url,
    )

    # Sample documents
    documents = [
        "The cat sat on the mat.",
        "Dogs are loyal pets.",
        "Python is a programming language.",
        "Machine learning is fascinating.",
    ]

    # Generate embeddings for documents using text-search-doc model
    doc_model = f"emb://{settings.yandex_embedder.folder_id}/text-search-doc/latest"
    doc_embeddings = []
    for doc in documents:
        fixed_text = get_trimmed_text(doc)
        response = client.embeddings.create(
            input=fixed_text,
            model=doc_model,
            encoding_format="float",
        )
        embedding = response.data[0].embedding
        doc_embeddings.append(embedding)
    doc_embeddings = np.array(doc_embeddings)

    # Function to perform vector search using cosine distance
    def vector_search(query, doc_embeddings, documents, top_k=1):
        # Get query embedding using text-search-query model
        query_model = (
            f"emb://{settings.yandex_embedder.folder_id}/text-search-query/latest"
        )
        fixed_query = get_trimmed_text(query)
        response = client.embeddings.create(
            input=fixed_query,
            model=query_model,
            encoding_format="float",
        )
        query_embedding = np.array(response.data[0].embedding)

        # Calculate cosine similarities manually with numpy
        similarities = []
        for doc_emb in doc_embeddings:
            dot_product = np.dot(query_embedding, doc_emb)
            norm_query = np.linalg.norm(query_embedding)
            norm_doc = np.linalg.norm(doc_emb)
            similarity = dot_product / (norm_query * norm_doc)
            similarities.append(similarity)
        similarities = np.array(similarities)
        # Cosine distance is 1 - similarity
        distances = 1 - similarities
        # Get top_k with smallest distances (most similar)
        top_indices = np.argsort(distances)[:top_k]
        results = [(documents[i], distances[i]) for i in top_indices]
        return results

    # Example query
    query = "Tell me about animals."
    results = vector_search(query, doc_embeddings, documents, top_k=2)
    for doc, distance in results:
        await logger.info(f"Document: {doc}, Cosine Distance: {distance:.4f}")

    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
