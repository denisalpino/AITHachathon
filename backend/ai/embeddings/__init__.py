"""
Custom embeddings module for backend AI services.

This module provides specialized embedding implementations and seamless integrations
with external AI services for advanced memory and retrieval capabilities.

Components:
    - YandexEmbedder: Custom embedder for Yandex Cloud foundation models
    - Factory registration: Automatic integration with mem0's embedder system
    - Environment configuration: Support for environment-based setup

Features:
    - Automatic monkey-patching of mem0's embedder factory
    - Drop-in replacement for OpenAI embedders
    - Environment-driven configuration
    - Production-ready error handling

Example:
    Basic usage with automatic configuration:

    ```python
    from ai.embeddings import YandexEmbedder

    # mem0 automatically uses YandexEmbedder when configured with "openai" provider
    from mem0 import Memory

    config = {
        "embedder": {
            "provider": "openai",  # Automatically replaced with YandexEmbedder
            "config": {},  # Configuration loaded from environment
        }
    }
    memory = Memory.from_config(config)
    ```

Note:
    This module performs automatic registration on import. The YandexEmbedder
    will be available to mem0 without any additional setup required.
"""

from mem0.utils.factory import EmbedderFactory

from .yandex import YandexEmbedder


def register_custom_embedders():
    """
    Register custom embedders with mem0's EmbedderFactory.

    This function performs monkey-patching to seamlessly integrate YandexEmbedder
    with mem0's embedder system. When mem0 requests an "openai" embedder,
    it automatically gets the YandexEmbedder instead.

    The registration enables drop-in replacement without requiring any changes
    to existing mem0 configuration or code.

    Technical Implementation:
        - Replaces `EmbedderFactory.provider_to_class["openai"]` with YandexEmbedder path
        - Uses string-based class reference to avoid circular import dependencies
        - Enables transparent substitution of embedder implementations

    Note:
        This function is called automatically on module import. Manual calling
        is not required and may cause duplicate registrations.

    Example:
        ```python
        from ai.embeddings import register_custom_embedders

        # Manual registration (usually not needed due to auto-registration)
        register_custom_embedders()

        # Now mem0 will use YandexEmbedder for "openai" provider
        ```
    """
    # Perform monkey-patching: replace OpenAI embedder with YandexEmbedder
    # Uses string path to avoid import-time circular dependencies
    EmbedderFactory.provider_to_class["openai"] = "ai.embeddings.yandex.YandexEmbedder"


# Automatic registration on module import
# This ensures YandexEmbedder is available whenever the module is imported
register_custom_embedders()

# Export public API
__all__ = ["YandexEmbedder", "register_custom_embedders"]
