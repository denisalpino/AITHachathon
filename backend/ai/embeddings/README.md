# YandexEmbedder for mem0 Integration

This module provides a custom YandexEmbedder that seamlessly integrates with mem0's memory management system, enabling the use of Yandex's embedding API while resolving the "Base64 encoding format is not supported" error.

## Table of Contents

- [Problem Solved](#problem-solved)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Implementation Details](#implementation-details)

## Problem Solved

The original issue occurred because mem0's built-in OpenAI embedder doesn't specify the `encoding_format` parameter, defaulting to base64 encoding which Yandex's API doesn't support. This custom implementation:

- ✅ **Fixed the Base64 encoding error** by explicitly setting `encoding_format="float"`
- ✅ **Supports memory-action aware embeddings** (different models for add/search operations)
- ✅ **Integrates seamlessly with mem0** without modifying the original source code
- ✅ **Handles Yandex-specific model naming** and configuration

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
     See [`backend/.env.example`](../../.env.example) for all required variables.

     **Note:** The embedder configuration is constructed automatically from these environment variables via [`backend/core/settings.py`](../../core/settings.py). You don't need to manually build config dictionaries.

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

## Configuration

### Environment Variables

Configure these in your `.env` file (see [`backend/.env.example`](../../.env.example)). All variables are automatically loaded by [`backend/core/settings.py`](../../core/settings.py):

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

**Important:** These environment variables are automatically loaded by [`backend/core/settings.py`](../../core/settings.py) and the embedder configuration is constructed automatically. You don't need to manually build config dictionaries. See the complete working example in [`backend/scripts/yandex_embedder_mem0_example.py`](../../scripts/yandex_embedder_mem0_example.py) for how this works in practice.

### mem0 Configuration

#### Automatic Configuration (Recommended)

The embedder configuration is constructed automatically from settings. See the complete example in [`backend/scripts/yandex_embedder_mem0_example.py`](../../scripts/yandex_embedder_mem0_example.py):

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

## Usage Examples

### Basic Usage with mem0

For complete working examples, see [`backend/scripts/yandex_embedder_mem0_example.py`](../../scripts/yandex_embedder_mem0_example.py).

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

## Implementation Details

### Key Files
- [`backend/ai/embeddings/yandex.py`](yandex.py): Main YandexEmbedder implementation with automatic settings loading
- [`backend/ai/embeddings/__init__.py`](__init__.py): Factory registration and auto-loading of YandexEmbedder
- [`backend/core/settings.py`](../../core/settings.py): Automatic configuration management from environment variables
- [`backend/.env.example`](../../.env.example): Environment variable templates with real Yandex configuration
- [`backend/scripts/yandex_embedder_mem0_example.py`](../../scripts/yandex_embedder_mem0_example.py): Complete working example demonstrating automatic configuration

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
