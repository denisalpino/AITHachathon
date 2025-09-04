"""
Custom embeddings module for backend AI services.

Provides specialized embedding implementations and integrations with external AI services for advanced memory and retrieval.

Components:
- YandexEmbedder: Custom embedder for Yandex Cloud foundation models
- Factory registration: Automatic integration with mem0's embedder system
- Environment configuration: Support for environment-based setup

Usage:
    from ai.embeddings import YandexEmbedder

    # mem0 automatically uses YandexEmbedder when configured with "openai" provider
    from mem0 import Memory

    config = {
        "embedder": {
            "provider": "openai",
            "config": {"api_key": "key", "openai_base_url": "yandex_endpoint"}
        }
    }
    memory = Memory.from_config(config)
"""

from mem0.utils.factory import EmbedderFactory

from .yandex import YandexEmbedder


def register_custom_embedders():
    """
    Register custom embedders with mem0's EmbedderFactory.

    Performs monkey-patching to integrate YandexEmbedder with mem0.
    When mem0 requests "openai" embedder, it gets YandexEmbedder instead.

    Technical Details:
    - Replaces EmbedderFactory.provider_to_class["openai"] with YandexEmbedder path
    - Enables drop-in replacement without configuration changes
    - Uses string path to avoid circular dependencies
    """
    # Perform monkey-patching: replace OpenAI embedder with YandexEmbedder
    # Uses string path to avoid import-time circular dependencies
    EmbedderFactory.provider_to_class["openai"] = "ai.embeddings.yandex.YandexEmbedder"


# Automatic registration on module import
# This ensures YandexEmbedder is available whenever the module is imported
register_custom_embedders()

# Export public API
__all__ = ["YandexEmbedder", "register_custom_embedders"]
