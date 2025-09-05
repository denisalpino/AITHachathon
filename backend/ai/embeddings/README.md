# YandexEmbedder for mem0 Integration

This module provides a custom YandexEmbedder that seamlessly integrates with mem0's memory management system, enabling the use of Yandex's embedding API while resolving the "Base64 encoding format is not supported" error.

## Table of Contents

- [Problem Solved](#problem-solved)
- [Quick Start](#quick-start)
- [How It Works](#how-it-works)
- [Usage Examples](#usage-examples)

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
```bash
cd backend
cp .env.example .env
# Edit .env with your actual Yandex API key, folder ID, etc.
```
- See [`backend/.env.example`](../../.env.example) for all required variables.
- **Note:** The embedder configuration is constructed automatically from these environment variables via [`backend/core/settings.py`](../../core/settings.py). You don't need to manually build config dictionaries.

3. **Start docker containers for backend services:**
```bash
docker-compose up -d
```

5. **Run the complete example:**
```bash
cd backend
uv run python scripts/yandex_embedder_mem0_example.py
```

6. **Expected output:**
```
INFO | Added messages to memory: {...}
INFO | Search result: {...}
```

## How It Works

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
