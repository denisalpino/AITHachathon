"""
Custom embeddings module for the backend.

This module provides custom embedding implementations and integrations,
including the YandexEmbedder for mem0 integration.
"""

from mem0.utils.factory import EmbedderFactory
from mem0.embeddings.configs import EmbedderConfig
from .yandex import YandexEmbedder


def register_custom_embedders():
    """
    Register custom embedders with mem0's EmbedderFactory.
    
    This function monkey-patches the EmbedderFactory to replace the OpenAI embedder
    with our YandexEmbedder when using Yandex endpoints.
    """
    # Replace OpenAI embedder with our YandexEmbedder
    # This is a simpler approach that avoids Pydantic validation issues
    EmbedderFactory.provider_to_class["openai"] = "core.embeddings.yandex.YandexEmbedder"


# Auto-register when module is imported
register_custom_embedders()

__all__ = ["YandexEmbedder", "register_custom_embedders"]