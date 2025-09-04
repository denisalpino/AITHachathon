# YandexEmbedder for mem0 Integration

This module provides a custom YandexEmbedder that seamlessly integrates with mem0's memory management system, enabling the use of Yandex's embedding API while resolving the "Base64 encoding format is not supported" error.

## Table of Contents

- [Problem Solved](#problem-solved)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Features](#features)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Implementation Details](#implementation-details)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## Problem Solved

The original issue occurred because mem0's built-in OpenAI embedder doesn't specify the `encoding_format` parameter, defaulting to base64 encoding which Yandex's API doesn't support. This custom implementation:

✅ **Fixed the Base64 encoding error** by explicitly setting `encoding_format="float"`
✅ **Supports memory-action aware embeddings** (different models for add/search operations)
✅ **Integrates seamlessly with mem0** without modifying the original source code
✅ **Handles Yandex-specific model naming** and configuration

## Quick Start

1. **Install dependencies and navigate to backend:**
   ```bash
   cd backend
   uv sync
   ```

2. **Configure environment variables:**
     Copy `backend/.env.example` to `backend/.env` and fill in your Yandex credentials:
     ```bash
     cd backend
     cp .env.example .env
     # Edit .env with your actual Yandex API key, folder ID, etc.
     ```
     See [`backend/.env.example`](../.env.example) for all required variables.

     **Note:** In production, the embedder configuration is constructed automatically from these environment variables via [`backend/core/settings.py`](../core/settings.py). You don't need to manually build config dictionaries.

3. **Start docker containers for backend services:**
    ```bash
    docker-compose up -d
    ```

5. **Run the complete example:**
    ```bash
    cd backend
    uv run python scripts/yandex_embedder_mem0_example.py
    ```
    This demonstrates full integration with automatic configuration from settings.

6. **Expected output:**
   ```
   INFO | Added messages to memory: {...}
   INFO | Search result: {...}
   ```

For detailed configuration and advanced usage, continue reading below.

## Architecture

```
YandexEmbedder Architecture
├── YandexEmbedderConfig (extends BaseEmbedderConfig)
│   ├── Yandex-specific parameters
│   └── Configuration validation
├── YandexEmbedder (extends EmbeddingBase)
│   ├── Model selection logic
│   ├── encoding_format="float" handling
│   └── Memory-action aware embeddings
└── Factory Registration (monkey patching)
    ├── Registers with mem0's EmbedderFactory
    └── Replaces OpenAI embedder when using Yandex endpoints
```

## Features

### 1. Memory-Action Aware Model Selection
- **Add/Update operations**: Uses `text-search-doc` model for document embeddings
- **Search operations**: Uses `text-search-query` model for query embeddings
- **Automatic selection**: Based on the `memory_action` parameter

### 2. Proper Yandex API Integration
- **Encoding format**: Always uses `encoding_format="float"`
- **Model naming**: Constructs correct Yandex model paths (`emb://folder_id/model_type/version`)
- **Error handling**: Provides clear error messages for configuration issues

### 3. Seamless mem0 Integration
- **No source code changes**: Uses monkey patching to extend mem0
- **Drop-in replacement**: Works with existing mem0 configurations
- **Dimension handling**: Correctly sets 256 dimensions for Yandex embeddings

## Configuration

### Automatic Configuration from Settings

The YandexEmbedder automatically loads configuration from [`backend/core/settings.py`](../core/settings.py). In production, you don't need to manually construct embedder configs - everything is handled automatically through the settings system.

### Environment Variables

Configure these in your `.env` file (see [`backend/.env.example`](../.env.example)). All variables are automatically loaded by [`backend/core/settings.py`](../core/settings.py):

#### Yandex Embedder Configuration
```bash
# Required: Yandex API credentials (from Yandex Cloud Console)
YANDEX_EMBEDDER_API_KEY=your_api_key_here                    # Your Yandex Cloud API key
YANDEX_EMBEDDER_BASE_URL=https://llm.api.cloud.yandex.net/v1 # Yandex API endpoint
YANDEX_EMBEDDER_FOLDER_ID=your_folder_id_here               # Your Yandex Cloud folder ID

# Optional: Model configuration (with defaults)
YANDEX_EMBEDDER_DOC_MODEL=text-search-doc                   # Model for document embeddings
YANDEX_EMBEDDER_DOC_MODEL_VERSION=latest                    # Document model version
YANDEX_EMBEDDER_QUERY_MODEL=text-search-query               # Model for query embeddings
YANDEX_EMBEDDER_QUERY_MODEL_VERSION=latest                  # Query model version
YANDEX_EMBEDDER_EMBEDDING_DIMS=256                          # Embedding dimensions (fixed for Yandex)
```

#### Yandex GPT Configuration (used in examples)
```bash
# Required for LLM integration in examples
YANDEX_GPT_API_KEY=your_api_key_here                        # Same API key as embedder
YANDEX_GPT_BASE_URL=https://llm.api.cloud.yandex.net/v1     # Same base URL as embedder
YANDEX_GPT_FOLDER_ID=your_folder_id_here                    # Same folder ID as embedder
YANDEX_GPT_MODEL_NAME=yandexgpt                             # GPT model name
YANDEX_GPT_MODEL_VERSION=latest                             # GPT model version
```

#### Vector Store Configuration (Qdrant)
```bash
# Required for vector storage in examples
QDRANT_HOST=localhost                                       # Qdrant server host
QDRANT_PORT=6333                                            # Qdrant server port
```

#### Graph Store Configuration (Neo4j - Optional)
```bash
# Optional: For advanced graph-based memory features
NEO4J_HOST=localhost                                        # Neo4j server host
NEO4J_HTTP_PORT=7474                                        # Neo4j HTTP port
NEO4J_BOLT_PORT=7687                                        # Neo4j Bolt port
NEO4J_USERNAME=neo4j                                        # Neo4j username
NEO4J_PASSWORD=secure_neo4j_password_123                    # Neo4j password
```

**Important:** In production, these environment variables are automatically loaded by [`backend/core/settings.py`](../core/settings.py) and the embedder configuration is constructed automatically. You don't need to manually build config dictionaries. See the complete working example in [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py) for how this works in practice.

### mem0 Configuration

#### Automatic Configuration (Recommended)

The embedder configuration is constructed automatically from settings. See the complete example in [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py):

```python
from mem0 import Memory
from ai.embeddings import register_custom_embedders  # Auto-registers YandexEmbedder
from core.settings import settings

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": settings.qdrant.host,
            "port": settings.qdrant.port,
            "collection_name": "mem0_yandex_256d",
            "embedding_model_dims": 256
        }
    },
    "embedder": {
        "provider": "openai",  # Automatically replaced with YandexEmbedder
        "config": {},  # Empty - YandexEmbedder gets settings internally
    },
    "llm": {
        "provider": "openai",
        "config": {
            "api_key": settings.yandex_gpt.api_key,
            "openai_base_url": settings.yandex_gpt.base_url,
            "model": settings.yandex_gpt.model_name,
        }
    }
}

memory = Memory.from_config(config)
```

#### How It Works

The YandexEmbedder uses **monkey-patching** to automatically replace mem0's OpenAI embedder. When you configure mem0 with `"provider": "openai"`, it automatically gets the YandexEmbedder instead. The embedder loads all configuration from `settings.yandex_embedder` - no manual configuration is supported.

**Technical Implementation:**
- Monkey-patching replaces `EmbedderFactory.provider_to_class["openai"]` with YandexEmbedder
- YandexEmbedder constructor ignores any passed config and always uses `settings.yandex_embedder`
- Model paths are constructed as `emb://{folder_id}/{model_type}/{version}`

#### Configuration Validation

The YandexEmbedder validates your configuration and provides helpful error messages:

- **Missing API Key**: `Yandex API key is required. Set YANDEX_EMBEDDER_API_KEY environment variable`
- **Missing Base URL**: `Yandex base URL is required. Set YANDEX_EMBEDDER_BASE_URL environment variable`
- **Missing Folder ID**: `Yandex folder ID is required. Set YANDEX_EMBEDDER_FOLDER_ID environment variable`

## Usage Examples

### Basic Usage with mem0

For complete working examples, see [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py).

```python
from mem0 import Memory
from ai.embeddings import register_custom_embedders  # Auto-registers YandexEmbedder
from core.settings import settings

# Configuration is loaded automatically from settings
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": settings.qdrant.host,  # e.g., "localhost"
            "port": settings.qdrant.port,  # e.g., 6333
            "collection_name": "mem0_yandex_256d",
            "embedding_model_dims": settings.yandex_embedder.embedding_dims  # 256
        }
    },
    "embedder": {
        "provider": "openai",  # Automatically replaced with YandexEmbedder
        "config": {},  # Empty - configuration loaded from settings
    },
    "llm": {
        "provider": "openai",
        "config": {
            "api_key": settings.yandex_gpt.api_key,
            "openai_base_url": settings.yandex_gpt.base_url,
            "model": settings.yandex_gpt.model_name,
        }
    }
}

memory = Memory.from_config(config)

# Add and search memories (see full example for complete implementation)
```

### Direct YandexEmbedder Usage

```python
from ai.embeddings.yandex import YandexEmbedder

# Always uses automatic configuration from settings
embedder = YandexEmbedder()  # Configuration loaded from settings automatically

# Get embeddings with different memory actions
doc_text = "This is a document about artificial intelligence and machine learning."
query_text = "What is AI?"

# Document embedding (uses text-search-doc model)
doc_embedding = embedder.embed(doc_text, memory_action="add")

# Query embedding (uses text-search-query model)
query_embedding = embedder.embed(query_text, memory_action="search")
```

**Note:** The YandexEmbedder does not support manual configuration. It always loads settings from `core.settings.yandex_embedder`. The constructor ignores any config parameter passed to it.

### Advanced Usage

For advanced usage examples including batch processing and complete integration, see the complete implementation in [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py).

The embedder automatically uses the appropriate models based on memory actions:
- Document operations: Uses `settings.yandex_embedder.doc_model` (e.g., "text-search-doc")
- Query operations: Uses `settings.yandex_embedder.query_model` (e.g., "text-search-query")

**Note:** All model configurations and API credentials are automatically loaded from [`backend/core/settings.py`](../core/settings.py) which reads from your `.env` file. See [`backend/.env.example`](../.env.example) for all available configuration options.

### Integration with Settings Module

This is the recommended approach for production use. The configuration is automatically constructed from [`backend/core/settings.py`](../core/settings.py). For a complete working example, see [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py):

```python
from core.settings import settings
from ai.embeddings import register_custom_embedders
from mem0 import Memory

# All configuration comes from settings - no manual values needed
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": settings.qdrant.host,  # e.g., "localhost"
            "port": settings.qdrant.port,  # e.g., 6333
            "collection_name": "mem0_yandex_256d",
            "embedding_model_dims": settings.yandex_embedder.embedding_dims  # 256
        }
    },
    "embedder": {
        "provider": "openai",  # Auto-replaced with YandexEmbedder
        "config": {}  # Empty - YandexEmbedder loads from settings
    },
    "llm": {
        "provider": "openai",
        "config": {
            "api_key": settings.yandex_gpt.api_key,
            "openai_base_url": settings.yandex_gpt.base_url,
            "model": settings.yandex_gpt.model_name
        }
    }
}

memory = Memory.from_config(config)
```

**Key Points:**
- Configuration is loaded automatically from `settings.yandex_embedder` and `settings.yandex_gpt`
- No need to manually specify API keys, URLs, or model paths
- Environment variables are defined in `.env` file (see [`backend/.env.example`](../.env.example))
- The embedder config is constructed automatically - you don't need to build it manually
- See the complete example in [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py) for production-ready usage

## Implementation Details

### Key Files
- [`backend/ai/embeddings/yandex.py`](yandex.py): Main YandexEmbedder implementation with automatic settings loading
- [`backend/ai/embeddings/__init__.py`](__init__.py): Factory registration and auto-loading of YandexEmbedder
- [`backend/core/settings.py`](../core/settings.py): Automatic configuration management from environment variables
- [`backend/.env.example`](../.env.example): Environment variable templates with real Yandex configuration
- [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py): Complete working example demonstrating automatic configuration

### Model Selection Logic

The YandexEmbedder automatically selects the appropriate model based on the memory operation:

```python
def _get_model_for_action(self, memory_action: Optional[str]) -> str:
    """
    Select appropriate model based on memory action.

    Args:
        memory_action: Type of memory operation ("add", "search", "update", or None)

    Returns:
        Full Yandex model path: emb://folder_id/model_type/version
    """
    if memory_action == "search":
        model_type = "text-search-query"  # Optimized for search queries
    else:  # "add", "update", or None
        model_type = "text-search-doc"    # Optimized for document embeddings

    return f"emb://{self.folder_id}/{model_type}/{self.base_model_version}"
```

**Model Usage:**
- `text-search-doc`: Better for document indexing and storage (add/update operations)
- `text-search-query`: Better for search queries (search operations)
- Full path format: `emb://[folder_id]/[model_type]/[version]`

## Testing

Run the complete working example to verify everything works with real configuration:
```bash
cd backend
uv run python scripts/yandex_embedder_mem0_example.py
```

This example demonstrates:
- Automatic configuration loading from [`backend/core/settings.py`](../core/settings.py)
- Memory storage with Yandex embeddings (256 dimensions)
- Semantic search capabilities using real Yandex API
- Proper error handling and logging

**Prerequisites:**
- Configure your `.env` file with actual Yandex credentials (see [`backend/.env.example`](../.env.example))
- Ensure Qdrant and Neo4j services are running
- The example uses real API calls, so valid credentials are required

Expected output shows successful memory operations with Yandex embeddings and demonstrates the automatic configuration system in action.

## Troubleshooting

### Common Issues

#### 1. "Base64 encoding format is not supported" Error
**Problem**: Getting Base64 encoding errors when using standard OpenAI embedders with Yandex.
**Solution**: This error should not occur with YandexEmbedder as it explicitly sets `encoding_format="float"`. If you encounter this, ensure you're using YandexEmbedder and not the standard OpenAI embedder.

#### 2. "Yandex API key is required" Error
**Problem**: Missing or invalid Yandex API credentials.
**Solution**:
- Ensure `YANDEX_EMBEDDER_API_KEY` is set in your `.env` file
- Verify the API key is valid and has foundation models access
- Check that your Yandex Cloud folder has the necessary permissions

#### 3. "Embedding dimensions must be 256" Error
**Problem**: Attempting to use non-standard embedding dimensions.
**Solution**: Yandex embeddings are fixed at 256 dimensions. This is not configurable.

#### 4. Connection/Timeout Errors
**Problem**: Unable to connect to Yandex API.
**Solution**:
- Verify `YANDEX_EMBEDDER_BASE_URL` is correct
- Check network connectivity
- Ensure your Yandex Cloud account has foundation models enabled
- Verify your folder ID is correct

#### 5. Model Selection Issues
**Problem**: Wrong model being used for operations.
**Solution**: The embedder automatically selects the correct model:
- `text-search-doc` for add/update operations
- `text-search-query` for search operations
- This behavior cannot be overridden

### Debug Tips

1. **Check Configuration Loading**:
   ```python
   from core.settings import settings
   print(settings.yandex_embedder.api_key)  # Should not be None
   print(settings.yandex_embedder.folder_id)  # Should be your folder ID
   ```

2. **Test Direct API Access**:
   ```python
   from ai.embeddings.yandex import YandexEmbedder
   embedder = YandexEmbedder()
   # This will fail with detailed error if config is wrong
   ```

3. **Verify Environment Variables**:
   ```bash
   # Check if variables are set
   echo $YANDEX_EMBEDDER_API_KEY
   echo $YANDEX_EMBEDDER_FOLDER_ID
   ```

### Getting Help

If you continue to have issues:
1. Check the example script: [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py)
2. Verify your Yandex Cloud Console settings
3. Ensure all required environment variables are set
4. Check the logs for detailed error messages
