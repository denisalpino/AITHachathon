"""
Custom embeddings module for backend AI services.

This module provides specialized embedding implementations and seamless integrations
with external AI services, enabling advanced memory and retrieval capabilities.

Main Components:
- **YandexEmbedder**: Custom embedder for Yandex Cloud foundation models
- **Factory Registration**: Automatic integration with mem0's embedder system
- **Environment Configuration**: Support for environment-based setup

Key Features:
- ✅ **Seamless mem0 Integration**: Monkey-patching for drop-in replacement
- ✅ **Yandex Cloud Support**: Native integration with Yandex embedding APIs
- ✅ **Auto-registration**: No manual setup required when importing
- ✅ **Environment Variables**: Flexible configuration via env vars

Usage:
    ```python
    # Import automatically registers YandexEmbedder with mem0
    from ai.embeddings import YandexEmbedder

    # Now mem0 will use YandexEmbedder when configured with "openai" provider
    from mem0 import Memory

    config = {
        "embedder": {
            "provider": "openai",  # Will use YandexEmbedder
            "config": {
                "api_key": "your_key",
                "openai_base_url": "https://your.yandex.endpoint.url",
                "model": "text-search-doc",
            },
        }
    }

    memory = Memory.from_config(config)
    ```
"""

from mem0.utils.factory import EmbedderFactory

from .yandex import YandexEmbedder


def register_custom_embedders():
    """
    Register custom embedders with mem0's EmbedderFactory.

    This function performs monkey-patching to seamlessly integrate YandexEmbedder
    with mem0's embedder system. When mem0 requests an "openai" embedder, it will
    automatically receive our YandexEmbedder instead.

    Technical Details:
    - **Monkey Patching**: Replaces EmbedderFactory.provider_to_class["openai"]
    - **Drop-in Replacement**: No changes needed to existing mem0 configurations
    - **Lazy Loading**: Import path string avoids circular dependencies
    - **Backward Compatibility**: Maintains existing mem0 API contracts

    Side Effects:
    - Modifies global EmbedderFactory state
    - Affects all subsequent mem0 Memory instances
    - Enables transparent Yandex integration

    Example:
        ```python
        # Before registration
        factory = EmbedderFactory()
        embedder_class = factory.provider_to_class["openai"]
        # Returns: <class 'mem0.embeddings.openai.OpenAIEmbedding'>

        # After calling register_custom_embedders()
        register_custom_embedders()
        embedder_class = factory.provider_to_class["openai"]
        # Returns: 'ai.embeddings.yandex.YandexEmbedder' (string path)
        ```

    Note:
        This approach avoids Pydantic validation issues that occur when trying
        to directly replace embedder classes in mem0's factory system.
    """
    # Perform monkey-patching: replace OpenAI embedder with YandexEmbedder
    # Uses string path to avoid import-time circular dependencies
    EmbedderFactory.provider_to_class["openai"] = "ai.embeddings.yandex.YandexEmbedder"


# Automatic registration on module import
# This ensures YandexEmbedder is available whenever the module is imported
register_custom_embedders()

# Export public API
__all__ = ["YandexEmbedder", "register_custom_embedders"]
