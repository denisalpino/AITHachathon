"""
Yandex Embedder implementation for mem0 integration.

This module provides a custom embedder that works with Yandex's OpenAI-compatible
embedding API, handling the specific requirements like encoding_format="float"
and proper model selection based on memory actions.
"""

import os
import warnings
from typing import Literal, Optional

from openai import OpenAI

from mem0.configs.embeddings.base import BaseEmbedderConfig
from mem0.embeddings.base import EmbeddingBase


class YandexEmbedderConfig(BaseEmbedderConfig):
    """
    Configuration class for YandexEmbedder.
    
    Extends BaseEmbedderConfig with Yandex-specific parameters.
    """
    
    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        embedding_dims: Optional[int] = None,
        folder_id: Optional[str] = None,
        base_url: Optional[str] = None,
        doc_model: Optional[str] = "text-search-doc",
        query_model: Optional[str] = "text-search-query", 
        **kwargs
    ):
        """
        Initialize YandexEmbedder configuration.
        
        Args:
            model: Base model name (will be combined with folder_id)
            api_key: Yandex API key
            embedding_dims: Embedding dimensions (default: 256 for Yandex)
            folder_id: Yandex folder ID
            base_url: Yandex API base URL
            doc_model: Model for document embeddings (add/update actions)
            query_model: Model for query embeddings (search actions)
            **kwargs: Additional configuration parameters
        """
        super().__init__(
            model=model,
            api_key=api_key,
            embedding_dims=embedding_dims or 256,  # Yandex default
            **kwargs
        )
        
        self.folder_id = folder_id
        self.base_url = base_url
        self.doc_model = doc_model
        self.query_model = query_model


class YandexEmbedder(EmbeddingBase):
    """
    Yandex Embedder implementation for mem0.
    
    This embedder handles Yandex's specific requirements:
    - Uses encoding_format="float" instead of base64
    - Selects appropriate models based on memory actions:
      - text-search-doc for add/update operations
      - text-search-query for search operations
    """
    
    def __init__(self, config: Optional[YandexEmbedderConfig] = None):
        """
        Initialize YandexEmbedder.
        
        Args:
            config: YandexEmbedder configuration
        """
        # Convert BaseEmbedderConfig to YandexEmbedderConfig if needed
        if config is not None and not isinstance(config, YandexEmbedderConfig):
            # Extract relevant parameters from base config
            yandex_config = YandexEmbedderConfig(
                model=getattr(config, 'model', None),
                api_key=getattr(config, 'api_key', None),
                embedding_dims=getattr(config, 'embedding_dims', 256),
                folder_id=getattr(config, 'folder_id', None),
                base_url=getattr(config, 'openai_base_url', None),
            )
            config = yandex_config
        elif config is None:
            config = YandexEmbedderConfig()
            
        super().__init__(config)
        
        # Get configuration from config or environment
        api_key = self.config.api_key or os.getenv("YANDEX_EMBEDDER_API_KEY")
        base_url = (
            getattr(self.config, 'base_url', None) or
            getattr(self.config, 'openai_base_url', None) or
            os.getenv("YANDEX_EMBEDDER_BASE_URL")
        )
        
        # Get folder_id - prioritize explicit config, then environment, then parse from model
        folder_id = getattr(self.config, 'folder_id', None) or os.getenv("YANDEX_EMBEDDER_FOLDER_ID")
        
        # For simplicity, always use "latest" as the base model version
        # The complex model parsing was causing issues
        self.base_model_version = "latest"
        self.config.embedding_dims = self.config.embedding_dims or 256
        
        if not api_key:
            raise ValueError("Yandex API key is required. Set YANDEX_EMBEDDER_API_KEY environment variable or provide in config.")
        if not base_url:
            raise ValueError("Yandex base URL is required. Set YANDEX_EMBEDDER_BASE_URL environment variable or provide in config.")
        if not folder_id:
            raise ValueError("Yandex folder ID is required. Set YANDEX_EMBEDDER_FOLDER_ID environment variable or provide in config.")
        
        # Store Yandex-specific config
        self.folder_id = folder_id
        self.doc_model = getattr(self.config, 'doc_model', 'text-search-doc')
        self.query_model = getattr(self.config, 'query_model', 'text-search-query')
        
        # YandexEmbedder initialized successfully
        
        # Initialize OpenAI client with Yandex endpoints
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

    def _get_model_for_action(self, memory_action: Optional[Literal["add", "search", "update"]] = None) -> str:
        """
        Get the appropriate model name for the given memory action.
        
        Args:
            memory_action: The type of memory operation
            
        Returns:
            str: Full model name for Yandex API
        """
        if memory_action == "search":
            # Use query model for search operations
            model_type = self.query_model
        else:
            # Use document model for add/update operations (default)
            model_type = self.doc_model
            
        # Construct full model path: emb://folder_id/model_type/version
        return f"emb://{self.folder_id}/{model_type}/{self.base_model_version}"

    def _get_trimmed_text(self, text: str) -> str:
        """
        Trim and normalize text for embedding.
        
        Args:
            text: Input text
            
        Returns:
            str: Normalized text
        """
        return ' '.join(text.replace('\n', ' ').split())

    def embed(self, text: str, memory_action: Optional[Literal["add", "search", "update"]] = None):
        """
        Get the embedding for the given text using Yandex API.

        Args:
            text (str): The text to embed.
            memory_action (optional): The type of embedding to use. 
                                    Must be one of "add", "search", or "update". 
                                    Defaults to None (uses document model).
        Returns:
            list: The embedding vector.
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
            
        # Normalize text
        normalized_text = self._get_trimmed_text(text)
        
        # Get appropriate model for the action
        model = self._get_model_for_action(memory_action)
        
        try:
            # Call Yandex API with proper encoding format
            response = self.client.embeddings.create(
                input=normalized_text,
                model=model,
                encoding_format="float"  # This is the key fix!
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            error_msg = f"Failed to get embedding from Yandex API: {str(e)}"
            if "Base64 encoding format is not supported" in str(e):
                error_msg += " (This error should not occur with YandexEmbedder)"
            raise RuntimeError(error_msg) from e

    def __repr__(self) -> str:
        """String representation of YandexEmbedder."""
        return f"YandexEmbedder(model={self.config.model}, folder_id={self.folder_id})"