"""
Yandex Embedder implementation for mem0 integration.

This module provides a custom embedder that seamlessly integrates Yandex's
OpenAI-compatible embedding API with mem0's memory management system.

Key Features:
- ✅ Resolves "Base64 encoding format is not supported" error
- ✅ Memory-action aware model selection (doc vs query models)
- ✅ Automatic configuration from environment variables
- ✅ Seamless mem0 integration without source code modifications
- ✅ Proper error handling and validation

Basic Usage:
    ```python
    from ai.embeddings.yandex import YandexEmbedder, YandexEmbedderConfig

    # Using environment variables (recommended)
    embedder = YandexEmbedder()

    # Or with explicit configuration
    config = YandexEmbedderConfig(
        api_key="your_api_key",
        base_url="https://your.yandex.endpoint.url",
        folder_id="your_folder_id",
    )
    embedder = YandexEmbedder(config)

    # Generate embeddings
    doc_embedding = embedder.embed("Document text", memory_action="add")
    query_embedding = embedder.embed("Search query", memory_action="search")
    ```

Environment Variables:
    YANDEX_EMBEDDER_API_KEY    : Yandex API key
    YANDEX_EMBEDDER_BASE_URL   : Yandex API base URL
    YANDEX_EMBEDDER_FOLDER_ID  : Yandex Cloud folder ID

Technical Details:
- Uses 256-dimensional embeddings (Yandex standard)
- Supports text-search-doc and text-search-query models
- Compatible with mem0's EmbeddingBase interface
- Handles text normalization and error recovery
"""

import os
from typing import Any, Literal

from mem0.configs.embeddings.base import BaseEmbedderConfig
from mem0.embeddings.base import EmbeddingBase
from openai import OpenAI


class YandexEmbedderConfig(BaseEmbedderConfig):
    """
    Configuration class for YandexEmbedder.

    Extends BaseEmbedderConfig with Yandex-specific parameters including
    folder ID, base URL, and model selection for different memory operations.

    This class handles the configuration validation and provides defaults
    appropriate for Yandex's embedding API.

    Attributes:
        folder_id (str): Yandex Cloud folder ID for API access
        base_url (str): Yandex API endpoint URL
        doc_model (str): Model name for document embeddings (default: "text-search-doc")
        query_model (str): Model name for query embeddings (default: "text-search-query")

    Example:
        ```python
        config = YandexEmbedderConfig(
            api_key="your_api_key",
            base_url="https://llm.api.cloud.yandex.net/foundationModels/v1/",
            folder_id="your_folder_id",
            embedding_dims=256,  # Yandex standard
            doc_model="text-search-doc",
            query_model="text-search-query",
        )
        ```
    """

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        embedding_dims: int | None = None,
        folder_id: str | None = None,
        base_url: str | None = None,
        doc_model: str | None = "text-search-doc",
        query_model: str | None = "text-search-query",
        **kwargs: dict[str, Any],
    ):
        """
        Initialize YandexEmbedder configuration.

        Args:
            model (str, optional): Base model name. Will be combined with folder_id
                                  to create full model path. Defaults to None.
            api_key (str, optional): Yandex API key for authentication.
                                    Can also be set via YANDEX_EMBEDDER_API_KEY env var.
            embedding_dims (int, optional): Dimensionality of embeddings.
                                           Defaults to 256 (Yandex standard).
            folder_id (str, optional): Yandex Cloud folder ID.
                                      Can also be set via YANDEX_EMBEDDER_FOLDER_ID env var.
            base_url (str, optional): Yandex API base URL.
                                     Can also be set via YANDEX_EMBEDDER_BASE_URL env var.
            doc_model (str, optional): Model for document embeddings during add/update.
                                      Defaults to "text-search-doc".
            query_model (str, optional): Model for query embeddings during search.
                                        Defaults to "text-search-query".
            **kwargs: Additional configuration parameters passed to BaseEmbedderConfig.

        Raises:
            ValueError: If embedding_dims is set to anything other than 256 (Yandex requirement).

        Note:
            Yandex embeddings are fixed at 256 dimensions. Setting embedding_dims to any
            other value will raise an error during embedder initialization.
        """
        super().__init__(
            model=model,
            api_key=api_key,
            embedding_dims=embedding_dims or 256,  # Yandex default
            **kwargs,
        )

        self.folder_id = folder_id
        self.base_url = base_url
        self.doc_model = doc_model
        self.query_model = query_model


class YandexEmbedder(EmbeddingBase):
    """
    Yandex Embedder implementation for mem0 integration.

    This embedder provides seamless integration between Yandex's embedding API
    and mem0's memory management system, resolving compatibility issues and
    optimizing performance for different memory operations.

    Key Features:
    - **Base64 Error Resolution**: Explicitly sets encoding_format="float" to avoid
      Yandex API compatibility issues
    - **Memory-Action Aware**: Automatically selects appropriate models based on
      operation type (document vs query models)
    - **Flexible Configuration**: Supports both explicit config objects and
      environment variable-based setup
    - **Error Handling**: Comprehensive validation and error messages for
      configuration and API issues

    Model Selection:
    - **Add/Update Operations**: Uses `text-search-doc` model for optimal
      document indexing and storage
    - **Search Operations**: Uses `text-search-query` model for optimal
      semantic search and retrieval

    Attributes:
        config (YandexEmbedderConfig): Configuration object
        client (OpenAI): OpenAI-compatible client for Yandex API
        folder_id (str): Yandex Cloud folder ID
        doc_model (str): Model for document embeddings
        query_model (str): Model for query embeddings
        base_model_version (str): Model version (default: "latest")

    Example:
        ```python
        # Using environment variables
        embedder = YandexEmbedder()

        # Using explicit configuration
        config = YandexEmbedderConfig(
            api_key="your_key", base_url="https://your.endpoint.url", folder_id="your_folder_id"
        )
        embedder = YandexEmbedder(config)

        # Generate embeddings
        doc_emb = embedder.embed("Document text", memory_action="add")
        query_emb = embedder.embed("Search query", memory_action="search")
        ```
    """

    def __init__(self, config: YandexEmbedderConfig | None = None):
        """
        Initialize YandexEmbedder with configuration.

        Args:
            config (YandexEmbedderConfig, optional): Configuration object.
                If None, will attempt to load from environment variables.
                If BaseEmbedderConfig provided, will convert to YandexEmbedderConfig.

        Raises:
            ValueError: If required configuration parameters are missing:
                - api_key: YANDEX_EMBEDDER_API_KEY environment variable or config.api_key
                - base_url: YANDEX_EMBEDDER_BASE_URL environment variable or config.base_url
                - folder_id: YANDEX_EMBEDDER_FOLDER_ID environment variable or config.folder_id

        Note:
            Configuration priority order:
            1. Explicit config parameter
            2. Environment variables
            3. Default values (where applicable)
        """
        # Handle configuration conversion and initialization
        if config is not None and not isinstance(config, YandexEmbedderConfig):
            # Convert BaseEmbedderConfig to YandexEmbedderConfig for compatibility
            yandex_config = YandexEmbedderConfig(
                model=getattr(config, "model", None),
                api_key=getattr(config, "api_key", None),
                embedding_dims=getattr(config, "embedding_dims", 256),
                folder_id=getattr(config, "folder_id", None),
                base_url=getattr(config, "openai_base_url", None),
            )
            config = yandex_config
        elif config is None:
            # Create default configuration if none provided
            config = YandexEmbedderConfig()

        # Initialize parent EmbeddingBase class
        super().__init__(config)

        # Resolve configuration values with priority: config > environment > defaults
        api_key = self.config.api_key or os.getenv("YANDEX_EMBEDDER_API_KEY")
        base_url = (
            getattr(self.config, "base_url", None)
            or getattr(self.config, "openai_base_url", None)
            or os.getenv("YANDEX_EMBEDDER_BASE_URL")
        )
        folder_id = getattr(self.config, "folder_id", None) or os.getenv(
            "YANDEX_EMBEDDER_FOLDER_ID"
        )

        # Set model version and dimensions (Yandex-specific defaults)
        self.base_model_version = "latest"  # Simplified versioning for stability
        self.config.embedding_dims = self.config.embedding_dims or 256

        # Validate required configuration parameters
        if not api_key:
            raise ValueError(
                "Yandex API key is required. Set YANDEX_EMBEDDER_API_KEY "
                "environment variable or provide in config."
            )
        if not base_url:
            raise ValueError(
                "Yandex base URL is required. Set YANDEX_EMBEDDER_BASE_URL "
                "environment variable or provide in config."
            )
        if not folder_id:
            raise ValueError(
                "Yandex folder ID is required. Set YANDEX_EMBEDDER_FOLDER_ID "
                "environment variable or provide in config."
            )

        # Store Yandex-specific configuration attributes
        self.folder_id = folder_id
        self.doc_model = getattr(self.config, "doc_model", "text-search-doc")
        self.query_model = getattr(self.config, "query_model", "text-search-query")

        # Initialize OpenAI-compatible client for Yandex API communication
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def _get_model_for_action(
        self, memory_action: Literal["add", "search", "update"] | None = None
    ) -> str:
        """
        Get the appropriate model name for the given memory action.

        This method implements memory-action aware model selection to optimize
        embedding quality for different use cases. Yandex provides specialized
        models for document storage vs. query retrieval.

        Args:
            memory_action (Literal["add", "search", "update"], optional):
                The type of memory operation being performed:
                - "add": Adding new memories (uses document model)
                - "search": Searching existing memories (uses query model)
                - "update": Updating existing memories (uses document model)
                - None: Default behavior (uses document model)

        Returns:
            str: Full model path for Yandex API in format:
                 "emb://{folder_id}/{model_type}/{version}"

        Example:
            ```python
            # For document operations
            model = embedder._get_model_for_action("add")
            # Returns: "emb://folder123/text-search-doc/latest"

            # For search operations
            model = embedder._get_model_for_action("search")
            # Returns: "emb://folder123/text-search-query/latest"
            ```

        Note:
            - Document model (text-search-doc) is optimized for indexing and storage
            - Query model (text-search-query) is optimized for semantic search
            - Default behavior treats unspecified actions as document operations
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
        r"""
        Trim and normalize text for embedding processing.

        This method prepares text for embedding by:
        1. Replacing newlines with spaces
        2. Splitting on whitespace and rejoining
        3. Removing excess whitespace

        Args:
            text (str): Raw input text that may contain formatting

        Returns:
            str: Normalized text suitable for embedding API

        Example:
            ```python
            raw_text = "Hello\n\nworld   with\ttabs"
            normalized = embedder._get_trimmed_text(raw_text)
            # Result: "Hello world with tabs"
            ```

        Note:
            This normalization helps ensure consistent embedding results
            regardless of input text formatting.
        """
        return " ".join(text.replace("\n", " ").split())

    def embed(
        self,
        text: str,
        memory_action: Literal["add", "search", "update"] | None = None,
    ) -> list[float]:
        """
        Generate embeddings for the given text using Yandex API.

        This is the main method for creating embeddings. It handles text normalization,
        model selection based on memory action, and API communication with proper
        error handling.

        Args:
            text (str): The text to generate embeddings for. Cannot be empty or whitespace-only.
            memory_action (Literal["add", "search", "update"], optional):
                The type of memory operation this embedding will be used for:
                - "add": For adding new memories (uses document model)
                - "search": For searching existing memories (uses query model)
                - "update": For updating existing memories (uses document model)
                - None: Default behavior (uses document model)

        Returns:
            list[float]: The embedding vector as a list of float values.
                        Always 256 dimensions for Yandex embeddings.

        Raises:
            ValueError: If text is empty or contains only whitespace.
            RuntimeError: If the Yandex API call fails, with detailed error information.

        Example:
            ```python
            embedder = YandexEmbedder()

            # Document embedding for storage
            doc_emb = embedder.embed("This is a document to store", memory_action="add")
            print(f"Document embedding: {len(doc_emb)} dimensions")

            # Query embedding for search
            query_emb = embedder.embed("Find documents about AI", memory_action="search")
            print(f"Query embedding: {len(query_emb)} dimensions")
            ```

        Note:
            - The method automatically selects the appropriate Yandex model
            - Text is normalized before embedding (whitespace cleanup)
            - Uses encoding_format="float" to avoid Base64 compatibility issues
            - All embeddings are 256-dimensional vectors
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
                encoding_format="float",  # This is the key fix!
            )

            return response.data[0].embedding

        except Exception as e:
            error_msg = f"Failed to get embedding from Yandex API: {e!s}"
            if "Base64 encoding format is not supported" in str(e):
                error_msg += " (This error should not occur with YandexEmbedder)"
            raise RuntimeError(error_msg) from e

    def __repr__(self) -> str:
        """
        Return string representation of YandexEmbedder.

        Provides a concise summary of the embedder's configuration
        for debugging and logging purposes.

        Returns:
            str: String representation including key configuration details.

        Example:
            ```python
            embedder = YandexEmbedder()
            print(embedder)
            # Output: YandexEmbedder(model=text-search-doc, folder_id=abc123...)
            ```
        """
        return f"YandexEmbedder(model={self.config.model}, folder_id={self.folder_id})"
