"""
Yandex Embedder with mem0 Integration Example.

This script demonstrates how to use YandexEmbedder with mem0's memory management system.
It shows the complete setup and usage of Yandex embeddings for both document storage
and semantic search operations.

The script performs the following:
1. Configures mem0 with Yandex embeddings (256 dimensions)
2. Adds sample conversation messages to memory
3. Searches the memory for relevant information
4. Demonstrates memory-action aware embeddings (doc vs query models)

Prerequisites:
- Yandex Cloud account with foundation models access
- Environment variables configured in settings
- Qdrant vector database running
- Neo4j graph database running (optional)

Usage:
    cd backend
    uv run python scripts/yandex_embedder_mem0_example.py

Expected output:
    INFO messages showing successful memory operations
    Search results demonstrating semantic retrieval
"""

import asyncio
import os
import sys

# Add current directory to Python path for local imports
sys.path.insert(0, ".")

from mem0 import Memory

# Import and register our custom YandexEmbedder with mem0
# This monkey-patches mem0's EmbedderFactory to use YandexEmbedder
# when "openai" provider is specified
from ai.embeddings import register_custom_embedders  # noqa: F401
from core.logging import setup_logger
from core.settings import settings

# Configure YandexEmbedder environment variables from settings
# These are automatically picked up by YandexEmbedder when initialized
os.environ["YANDEX_EMBEDDER_API_KEY"] = settings.yandex_embedder.api_key
os.environ["YANDEX_EMBEDDER_BASE_URL"] = settings.yandex_embedder.base_url
os.environ["YANDEX_EMBEDDER_FOLDER_ID"] = settings.yandex_embedder.folder_id


async def main():
    """
    Main demonstration function for YandexEmbedder with mem0.

    This function showcases:
    1. Complete mem0 configuration with Yandex embeddings
    2. Memory storage with conversation context
    3. Semantic search using Yandex embeddings
    4. Proper logging and error handling

    The example uses a conversation about movie preferences to demonstrate
    how mem0 can learn and retrieve user preferences using Yandex embeddings.
    """
    # Initialize structured logging
    logger = await setup_logger(__name__)

    # Build comprehensive mem0 configuration
    # This config integrates multiple components: vector store, LLM, embedder, and graph store
    config = {
        # Vector Store Configuration
        # Qdrant is used for storing and searching embeddings
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "host": settings.qdrant.host,
                "port": settings.qdrant.port,
                "collection_name": "mem0_yandex_256d",
                # Unique name indicating Yandex 256d embeddings
                "embedding_model_dims": 256,
                # Critical: Yandex uses 256 dimensions, not 1536 like OpenAI
            },
        },
        # Language Model Configuration
        # Using YandexGPT for conversational AI capabilities
        "llm": {
            "provider": "openai",  # Using OpenAI-compatible interface
            "config": {
                "api_key": settings.yandex_gpt.api_key,
                "openai_base_url": settings.yandex_gpt.base_url,
                "model": settings.yandex_gpt.model_name,
            },
        },
        # Embedder Configuration
        # This is where YandexEmbedder is automatically used via monkey-patching
        "embedder": {
            "provider": "openai",  # Will be replaced with YandexEmbedder
            "config": {
                "api_key": settings.yandex_embedder.api_key,
                "openai_base_url": settings.yandex_embedder.base_url,
                "model": settings.yandex_embedder.model_name,
                "embedding_dims": settings.yandex_embedder.embedding_dims,
                # Must match vector store dimensions
            },
        },
        # Graph Store Configuration (Optional)
        # Neo4j for relationship storage and graph-based memory
        "graph_store": {
            "provider": "neo4j",
            "config": {
                "url": settings.neo4j.url,
                "username": settings.neo4j.username,
                "password": settings.neo4j.password,
            },
        },
        # Memory-specific settings
        "history_db_path": settings.mem0.history_db_path,
        "version": settings.mem0.version,
    }

    # Add custom prompts for advanced memory processing (if configured)
    # These allow customization of how mem0 extracts and updates facts
    if settings.mem0.custom_fact_extraction_prompt:
        config["custom_fact_extraction_prompt"] = settings.mem0.custom_fact_extraction_prompt
    if settings.mem0.custom_update_memory_prompt:
        config["custom_update_memory_prompt"] = settings.mem0.custom_update_memory_prompt

    # Initialize mem0 Memory instance with the complete configuration
    # This creates connections to all configured stores and initializes the embedder
    m = Memory.from_config(config)

    # Sample conversation demonstrating memory learning
    # This conversation shows how mem0 can learn user preferences over time
    messages = [
        {
            "role": "user",
            "content": "I'm planning to watch a movie tonight. Any recommendations?",
        },
        {
            "role": "assistant",
            "content": "How about thriller movies? They can be quite engaging.",
        },
        {
            "role": "user",
            "content": "I'm not a big fan of thriller movies but I love sci-fi movies.",
        },
        {
            "role": "assistant",
            "content": (
                "Got it! I'll avoid thriller recommendations and suggest "
                "sci-fi movies in the future."
            ),
        },
    ]

    # Add the conversation to memory
    # This will:
    # 1. Extract facts from the conversation using the LLM
    # 2. Generate embeddings for the content using YandexEmbedder
    # 3. Store everything in the vector store and graph store
    result = m.add(messages, user_id="john")
    await logger.info(f"Added messages to memory: {result}")

    # Search the memory using semantic search
    # This demonstrates how YandexEmbedder enables accurate retrieval
    # The search query will be embedded and compared against stored memories
    search_query = "What movie genre does John like?"
    search_result = m.search(search_query, user_id="john")
    await logger.info(f"Search result for '{search_query}': {search_result}")

    # Clean shutdown of logging system
    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
