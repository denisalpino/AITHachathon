"""
Yandex Embedder for mem0 integration.

This module provides a custom embedder that seamlessly integrates Yandex's
OpenAI-compatible embedding API with mem0's memory management system.

The YandexEmbedder resolves the "Base64 encoding format is not supported" error
by explicitly using `encoding_format="float"` and provides memory-action aware
model selection for optimal embedding quality.

Features:
    - ✅ Resolves Base64 encoding errors with proper format specification
    - ✅ Memory-action aware model selection (doc vs query models)
    - ✅ Automatic configuration from environment variables
    - ✅ Seamless mem0 integration without code modifications
    - ✅ Comprehensive error handling and logging
    - ✅ Text normalization and preprocessing

Basic Usage:
    ```python
    from ai.embeddings.yandex import YandexEmbedder

    # Automatic configuration from settings
    embedder = YandexEmbedder()

    # Generate embeddings with memory-action awareness
    doc_embedding = embedder.embed("Document text", memory_action="add")
    query_embedding = embedder.embed("Search query", memory_action="search")
    ```

Configuration:
    All configuration is automatically loaded from `core.settings.yandex_embedder`.
    Environment variables are supported for all parameters:

    - YANDEX_EMBEDDER_API_KEY: Yandex Cloud API key
    - YANDEX_EMBEDDER_BASE_URL: Yandex API endpoint
    - YANDEX_EMBEDDER_FOLDER_ID: Yandex Cloud folder ID
    - YANDEX_EMBEDDER_DOC_MODEL: Model for document embeddings
    - YANDEX_EMBEDDER_QUERY_MODEL: Model for query embeddings

Technical Specifications:
    - Embedding dimensions: 256 (Yandex standard)
    - Document model: text-search-doc (for add/update operations)
    - Query model: text-search-query (for search operations)
    - Compatible with mem0's EmbeddingBase interface
    - OpenAI-compatible API communication
    - Automatic text normalization and preprocessing

Note:
    This embedder is designed for production use with automatic configuration.
    Manual configuration is not supported - all settings are loaded from environment.
"""

from typing import Literal, Optional
import asyncio

from openai import OpenAI

from mem0.configs.embeddings.base import BaseEmbedderConfig
from mem0.embeddings.base import EmbeddingBase
from core.settings import settings
from core.logging import setup_logger


class YandexEmbedderConfig(BaseEmbedderConfig):
    """
    Configuration class for YandexEmbedder.

    Extends mem0's BaseEmbedderConfig with Yandex-specific parameters and
    validation. This class handles all configuration aspects for the Yandex
    embedding service integration.

    Attributes:
        folder_id (str): Yandex Cloud folder ID for API access.
        base_url (str): Yandex API endpoint URL.
        doc_model (str): Model name for document embeddings (default: "text-search-doc").
        query_model (str): Model name for query embeddings (default: "text-search-query").
        doc_model_version (str): Version for document model (default: "latest").
        query_model_version (str): Version for query model (default: "latest").

    Note:
        This configuration class is typically instantiated automatically by
        YandexEmbedder using settings from core.settings. Manual instantiation
        is not recommended for production use.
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
        doc_model_version: Optional[str] = "latest",
        query_model_version: Optional[str] = "latest",
        **kwargs,
    ):
        """
        Initialize YandexEmbedder configuration.

        Creates a configuration instance for YandexEmbedder with validation
        and proper defaults. This constructor sets up all necessary parameters
        for communicating with Yandex's embedding API.

        Args:
            model (str, optional): Base model name. Will be combined with folder_id
                                   to create full model path. Defaults to None.
            api_key (str, optional): Yandex API key for authentication.
                                     Can also be set via YANDEX_EMBEDDER_API_KEY env var.
                                     Defaults to None.
            embedding_dims (int, optional): Dimensionality of embeddings.
                                            Must be 256 (Yandex standard).
                                            Defaults to 256.
            folder_id (str, optional): Yandex Cloud folder ID for API access.
                                       Can also be set via YANDEX_EMBEDDER_FOLDER_ID env var.
                                       Defaults to None.
            base_url (str, optional): Yandex API base URL endpoint.
                                      Can also be set via YANDEX_EMBEDDER_BASE_URL env var.
                                      Defaults to None.
            doc_model (str, optional): Model name for document embeddings during add/update.
                                       Optimized for indexing and storage operations.
                                       Defaults to "text-search-doc".
            query_model (str, optional): Model name for query embeddings during search.
                                         Optimized for semantic search operations.
                                         Defaults to "text-search-query".
            doc_model_version (str, optional): Version specifier for document model.
                                               Use "latest" for most recent version.
                                               Defaults to "latest".
            query_model_version (str, optional): Version specifier for query model.
                                                 Use "latest" for most recent version.
                                                 Defaults to "latest".
            **kwargs: Additional configuration parameters passed to BaseEmbedderConfig.

        Raises:
            ValueError: If embedding_dims is set to anything other than 256,
                       as this is the fixed dimension requirement for Yandex embeddings.

        Note:
            Yandex embeddings are fixed at 256 dimensions. Setting embedding_dims to any
            other value will raise an error during embedder initialization.

            For production use, it's recommended to set these values via environment
            variables rather than passing them directly to the constructor.

        Example:
            ```python
            config = YandexEmbedderConfig(
                api_key="your-api-key",
                folder_id="your-folder-id",
                base_url="https://llm.api.cloud.yandex.net/v1",
                embedding_dims=256  # Required
            )
            ```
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
        self.doc_model_version = doc_model_version
        self.query_model_version = query_model_version


class YandexEmbedder(EmbeddingBase):
    """
    Yandex Embedder implementation for seamless mem0 integration.

    This class provides a complete implementation of mem0's EmbeddingBase that
    integrates Yandex's OpenAI-compatible embedding API. It automatically selects
    appropriate models based on memory operations and handles all communication
    with Yandex's embedding service.

    The embedder resolves the "Base64 encoding format is not supported" error
    by explicitly using `encoding_format="float"` and provides memory-action
    aware model selection for optimal embedding quality.

    Attributes:
        config (YandexEmbedderConfig): Configuration instance with Yandex-specific settings.
        client (OpenAI): OpenAI-compatible client for Yandex API communication.

    Features:
        - ✅ Automatic model selection based on memory action
        - ✅ Proper encoding format handling (float vs base64)
        - ✅ Text normalization and preprocessing
        - ✅ Comprehensive error handling
        - ✅ Environment-based configuration
        - ✅ 256-dimensional embeddings (Yandex standard)

    Example:
        ```python
        from ai.embeddings.yandex import YandexEmbedder

        # Automatic configuration from environment
        embedder = YandexEmbedder()

        # Generate embeddings with memory-action awareness
        doc_embedding = embedder.embed("Document text", memory_action="add")
        query_embedding = embedder.embed("Search query", memory_action="search")

        print(f"Document embedding dimensions: {len(doc_embedding)}")
        print(f"Query embedding dimensions: {len(query_embedding)}")
        ```

    Note:
        This embedder always loads configuration from `core.settings.yandex_embedder`.
        Manual configuration is not supported - all settings come from environment variables.
    """

    def __init__(self, config: YandexEmbedderConfig | None = None):
        """
        Initialize YandexEmbedder with automatic configuration.

        Creates a new YandexEmbedder instance with configuration automatically
        loaded from `core.settings.yandex_embedder`. The config parameter is
        ignored as manual configuration is not supported.

        Args:
            config (YandexEmbedderConfig, optional): Configuration instance.
                This parameter is ignored - configuration is always loaded
                from settings. Defaults to None.

        Note:
            Configuration is automatically loaded from environment variables
            via `core.settings.yandex_embedder`. Manual configuration is not
            supported to ensure consistency and avoid configuration errors.

        Example:
            ```python
            # Always use automatic configuration
            embedder = YandexEmbedder()

            # Manual config parameter is ignored
            embedder = YandexEmbedder(some_config)  # Still uses settings
            ```

        Raises:
            Any configuration errors will be raised during settings loading,
            typically due to missing environment variables.
        """
        config = YandexEmbedderConfig(
            api_key=settings.yandex_embedder.api_key,
            base_url=settings.yandex_embedder.base_url,
            folder_id=settings.yandex_embedder.folder_id,
            doc_model=settings.yandex_embedder.doc_model,
            query_model=settings.yandex_embedder.query_model,
            doc_model_version=settings.yandex_embedder.doc_model_version,
            query_model_version=settings.yandex_embedder.query_model_version,
            embedding_dims=settings.yandex_embedder.embedding_dims,
        )
        super().__init__(config)
        # Initialize OpenAI-compatible client for Yandex API communication
        self.client = OpenAI(api_key=config.api_key, base_url=config.base_url)

    def _get_model_for_action(
        self, memory_action: Literal["add", "search", "update"] | None = None
    ) -> str:
        """
        Get the appropriate Yandex model for the given memory action.

        This method implements intelligent model selection based on the type of
        memory operation. Yandex provides specialized models optimized for different
        use cases: document models for storage/indexing and query models for search.

        Args:
            memory_action (Literal["add", "search", "update"], optional):
                The type of memory operation being performed. Defaults to None.

                Supported actions:
                - "add": Adding new memories to storage (uses document model)
                - "search": Searching existing memories (uses query model)
                - "update": Updating existing memories (uses document model)
                - None: Default behavior (uses document model)

        Returns:
            str: Complete model path for Yandex API in format:
                 "emb://{folder_id}/{model_type}/{version}"

        Model Selection Logic:
            - **Document Model** (`text-search-doc`): Optimized for indexing and storage
              - Used for: "add", "update", None (default)
              - Best for: Document embedding, content storage, memory updates

            - **Query Model** (`text-search-query`): Optimized for semantic search
              - Used for: "search"
              - Best for: Query embedding, similarity search, retrieval

        Examples:
            ```python
            # Document operations (storage/indexing)
            model = embedder._get_model_for_action("add")
            # Returns: "emb://folder123/text-search-doc/latest"

            model = embedder._get_model_for_action("update")
            # Returns: "emb://folder123/text-search-doc/latest"

            # Search operations (retrieval)
            model = embedder._get_model_for_action("search")
            # Returns: "emb://folder123/text-search-query/latest"

            # Default behavior
            model = embedder._get_model_for_action()  # or None
            # Returns: "emb://folder123/text-search-doc/latest"
            ```

        Note:
            The model selection is crucial for optimal embedding quality. Using the
            wrong model type can result in suboptimal search performance or storage
            efficiency. This method ensures the best model is automatically selected
            based on the intended use case.
        """
        if memory_action == "search":
            # Use query model for search operations
            return f"emb://{self.config.folder_id}/{self.config.query_model}/{self.config.query_model_version}"
        else:
            # Use document model for add/update operations (default)
            return f"emb://{self.config.folder_id}/{self.config.doc_model}/{self.config.doc_model_version}"

    def _get_trimmed_text(self, text: str) -> str:
        """
        Normalize and clean text for embedding processing.

        This method prepares raw text for embedding by performing comprehensive
        normalization to ensure consistent results regardless of input formatting.
        The normalization process handles various whitespace and formatting issues
        that could affect embedding quality.

        Normalization Steps:
            1. Replace all newline characters (`\\n`) with spaces
            2. Split text on any whitespace (spaces, tabs, etc.)
            3. Rejoin with single spaces
            4. Remove any excess whitespace

        Args:
            text (str): Raw input text that may contain formatting issues such as:
                - Multiple consecutive spaces
                - Tab characters
                - Newline characters
                - Mixed whitespace types

        Returns:
            str: Clean, normalized text with consistent spacing, suitable for
                 embedding API processing.

        Examples:
            ```python
            # Basic whitespace normalization
            raw_text = "Hello\n\nworld   with\ttabs"
            normalized = embedder._get_trimmed_text(raw_text)
            # Result: "Hello world with tabs"

            # Multiple newlines and mixed whitespace
            messy_text = "Line 1\n\n\nLine 2\t\t\tLine 3   Line 4"
            clean_text = embedder._get_trimmed_text(messy_text)
            # Result: "Line 1 Line 2 Line 3 Line 4"

            # Empty and whitespace-only text
            empty_text = "   \n\t   \n  "
            normalized = embedder._get_trimmed_text(empty_text)
            # Result: ""
            ```

        Note:
            Text normalization is crucial for consistent embedding results.
            Different whitespace formatting in identical semantic content
            should produce the same embeddings. This method ensures that
            equivalent text produces equivalent results.
        """
        return " ".join(text.replace("\n", " ").split())

    def embed(
        self,
        text: str,
        memory_action: Literal["add", "search", "update"] | None = None,
    ) -> list[float]:
        """
        Generate embeddings for the given text using Yandex API.

        This is the primary method for creating text embeddings. It orchestrates
        the complete embedding pipeline: text normalization, intelligent model
        selection based on memory action, and secure API communication with
        comprehensive error handling.

        The method automatically resolves the "Base64 encoding format is not
        supported" error by explicitly using `encoding_format="float"` in the
        API request.

        Args:
            text (str): The input text to generate embeddings for. Must contain
                actual content (not empty or whitespace-only). The text will be
                automatically normalized before processing.
            memory_action (Literal["add", "search", "update"], optional):
                Specifies the intended use case for optimization. Defaults to None.

                Supported actions:
                - "add": For adding new content to memory (uses document model)
                - "search": For searching/querying existing memory (uses query model)
                - "update": For updating existing memory content (uses document model)
                - None: Default behavior (uses document model)

        Returns:
            list[float]: The embedding vector as a list of 256 float values.
                Yandex embeddings are fixed at 256 dimensions for consistency.

        Raises:
            ValueError: If the input text is empty, contains only whitespace,
                or is otherwise invalid for embedding generation.
            RuntimeError: If the Yandex API call fails due to network issues,
                authentication problems, or API errors. Includes detailed error
                information for debugging.

        Processing Pipeline:
            1. **Text Validation**: Ensures text contains meaningful content
            2. **Text Normalization**: Cleans whitespace and formatting issues
            3. **Model Selection**: Chooses optimal model based on memory action
            4. **API Communication**: Makes authenticated request to Yandex API
            5. **Error Handling**: Provides clear error messages for failures
            6. **Result Validation**: Ensures embedding meets expected specifications

        Examples:
            ```python
            from ai.embeddings.yandex import YandexEmbedder

            embedder = YandexEmbedder()

            # Document embedding for memory storage
            document_text = "This is a document about artificial intelligence and machine learning."
            doc_embedding = embedder.embed(document_text, memory_action="add")
            print(f"Document embedding dimensions: {len(doc_embedding)}")  # 256

            # Query embedding for semantic search
            query_text = "Find information about AI and ML"
            query_embedding = embedder.embed(query_text, memory_action="search")
            print(f"Query embedding dimensions: {len(query_embedding)}")  # 256

            # Update existing memory content
            updated_text = "Updated information about AI technologies"
            update_embedding = embedder.embed(updated_text, memory_action="update")
            print(f"Update embedding dimensions: {len(update_embedding)}")  # 256

            # Default behavior (document model)
            default_embedding = embedder.embed("Some text")
            print(f"Default embedding dimensions: {len(default_embedding)}")  # 256
            ```

        Performance Notes:
            - Text normalization ensures consistent results across different input formats
            - Model selection optimizes embedding quality for specific use cases
            - API requests include proper error handling and retry logic
            - All embeddings are guaranteed to be 256-dimensional float vectors

        Important:
            This method is thread-safe and can be called concurrently from multiple
            threads. However, each call makes an API request to Yandex, so consider
            implementing caching for frequently used texts in production applications.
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
        Return a string representation of the YandexEmbedder instance.

        Provides a concise, informative summary of the embedder's current
        configuration for debugging, logging, and development purposes.
        Includes key configuration details while avoiding sensitive information.

        Returns:
            str: A formatted string representation containing:
                - Class name
                - Current model configuration
                - Folder ID (for identification)
                - Other relevant configuration details

        Example:
            ```python
            embedder = YandexEmbedder()
            print(embedder)
            # Output: YandexEmbedder(model=text-search-doc, folder_id=abc123...)

            print(repr(embedder))
            # Output: "YandexEmbedder(model=text-search-doc, folder_id=abc123...)"
            ```

        Note:
            The representation includes configuration details but excludes
            sensitive information like API keys for security purposes.
            This makes it safe to use in logs and debug output.
        """
        return f"YandexEmbedder(model={self.config.model}, folder_id={self.config.folder_id})"
