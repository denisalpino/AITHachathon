import asyncio
import os
import sys

sys.path.insert(0, ".")

from mem0 import Memory
from core.settings import settings
from core.logging import setup_logger

# Import our custom embedder to register it with mem0
from ai.embeddings import register_custom_embedders  # noqa: F401

# Set environment variables for YandexEmbedder
os.environ["YANDEX_EMBEDDER_API_KEY"] = settings.yandex_embedder.api_key
os.environ["YANDEX_EMBEDDER_BASE_URL"] = settings.yandex_embedder.base_url
os.environ["YANDEX_EMBEDDER_FOLDER_ID"] = settings.yandex_embedder.folder_id


async def main():
    logger = await setup_logger(__name__)

    # Build Mem0 config from settings using Yandex
    config = {
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "host": settings.qdrant.host,
                "port": settings.qdrant.port,
                "collection_name": "mem0_yandex_256d",  # Use collection name that indicates dimensions
                "embedding_model_dims": 256,  # Yandex embedding dimensions
            },
        },
        "llm": {
            "provider": "openai",
            "config": {
                "api_key": settings.yandex_gpt.api_key,
                "openai_base_url": settings.yandex_gpt.base_url,
                "model": settings.yandex_gpt.model_name,
            },
        },
        "embedder": {
            "provider": "openai",
            "config": {
                "api_key": settings.yandex_embedder.api_key,
                "openai_base_url": settings.yandex_embedder.base_url,
                "model": settings.yandex_embedder.model_name,
                "embedding_dims": 256,  # Yandex embedding dimensions
            },
        },
        "graph_store": {
            "provider": "neo4j",
            "config": {
                "url": settings.neo4j.url,
                "username": settings.neo4j.username,
                "password": settings.neo4j.password,
            },
        },
        "history_db_path": settings.mem0.history_db_path,
        "version": settings.mem0.version,
    }

    # Add custom prompts if set
    if settings.mem0.custom_fact_extraction_prompt:
        config["custom_fact_extraction_prompt"] = (
            settings.mem0.custom_fact_extraction_prompt
        )
    if settings.mem0.custom_update_memory_prompt:
        config["custom_update_memory_prompt"] = (
            settings.mem0.custom_update_memory_prompt
        )

    # Initialize Memory with config
    m = Memory.from_config(config)

    # Sample messages
    messages = [
        {
            "role": "user",
            "content": "I'm planning to watch a movie tonight. Any recommendations?",
        },
        {
            "role": "assistant",
            "content": "How about a thriller movies? They can be quite engaging.",
        },
        {
            "role": "user",
            "content": "I'm not a big fan of thriller movies but I love sci-fi movies.",
        },
        {
            "role": "assistant",
            "content": "Got it! I'll avoid thriller recommendations and suggest sci-fi movies in the future.",
        },
    ]

    # Add messages to memory
    result = m.add(messages, user_id="john")
    await logger.info(f"Added messages to memory: {result}")

    # Search memory
    search_result = m.search("What movie genre does John like?", user_id="john")
    await logger.info(f"Search result: {search_result}")

    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
