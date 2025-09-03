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
- [Comparison: Before vs After](#comparison-before-vs-after)
- [License](#license)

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

2. **Set environment variables:**
   ```bash
   export YANDEX_EMBEDDER_API_KEY="your_api_key"
   export YANDEX_EMBEDDER_BASE_URL="https://your.yandex.endpoint.url"
   export YANDEX_EMBEDDER_FOLDER_ID="your_folder_id"
   ```

3. **Run the example:**
   ```bash
   uv run python scripts/yandex_embedder_mem0_example.py
   ```

4. **Expected output:**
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

### Environment Variables

Set these environment variables in your `.env` file or export them in your shell:

```bash
# Required: Yandex API credentials
YANDEX_EMBEDDER_API_KEY=your_yandex_api_key_here
YANDEX_EMBEDDER_BASE_URL=https://your.yandex.endpoint.url
YANDEX_EMBEDDER_FOLDER_ID=your_yandex_folder_id

# Optional: Override default model versions
YANDEX_EMBEDDER_MODEL_VERSION=latest
```

### mem0 Configuration

#### Basic Configuration
```python
from mem0 import Memory

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "mem0_yandex_256d",  # Use unique name for 256d embeddings
            "embedding_model_dims": 256  # Critical: Yandex uses 256 dimensions
        }
    },
    "embedder": {
        "provider": "openai",  # This gets monkey-patched to YandexEmbedder
        "config": {
            "api_key": os.getenv("YANDEX_EMBEDDER_API_KEY"),
            "openai_base_url": os.getenv("YANDEX_EMBEDDER_BASE_URL"),
            "model": "text-search-doc",  # Base model name (will be combined with folder_id)
            "embedding_dims": 256
        }
    }
}

memory = Memory.from_config(config)
```

#### Advanced Configuration with Custom Models
```python
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "mem0_yandex_custom_256d",
            "embedding_model_dims": 256
        }
    },
    "embedder": {
        "provider": "openai",
        "config": {
            "api_key": os.getenv("YANDEX_EMBEDDER_API_KEY"),
            "openai_base_url": os.getenv("YANDEX_EMBEDDER_BASE_URL"),
            "model": "custom-model-name",
            "embedding_dims": 256
        }
    },
    "llm": {
        "provider": "openai",
        "config": {
            "api_key": os.getenv("YANDEX_GPT_API_KEY"),
            "openai_base_url": os.getenv("YANDEX_GPT_BASE_URL"),
            "model": "yandexgpt-lite"
        }
    }
}
```

#### Configuration Validation

The YandexEmbedder validates your configuration and provides helpful error messages:

- **Missing API Key**: `Yandex API key is required. Set YANDEX_EMBEDDER_API_KEY environment variable`
- **Missing Base URL**: `Yandex base URL is required. Set YANDEX_EMBEDDER_BASE_URL environment variable`
- **Missing Folder ID**: `Yandex folder ID is required. Set YANDEX_EMBEDDER_FOLDER_ID environment variable`

## Usage Examples

### Basic Usage with mem0

```python
import os
import sys
sys.path.insert(0, ".")  # Add current directory to Python path

from mem0 import Memory
from ai.embeddings import register_custom_embedders  # Auto-registers YandexEmbedder

# Set environment variables (or load from settings)
os.environ["YANDEX_EMBEDDER_API_KEY"] = "your_api_key"
os.environ["YANDEX_EMBEDDER_BASE_URL"] = "https://your.yandex.endpoint.url"
os.environ["YANDEX_EMBEDDER_FOLDER_ID"] = "your_folder_id"

# Configure mem0 with Yandex embeddings
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "mem0_yandex_256d",
            "embedding_model_dims": 256  # Yandex uses 256 dimensions
        }
    },
    "embedder": {
        "provider": "openai",  # Automatically replaced with YandexEmbedder
        "config": {
            "api_key": os.getenv("YANDEX_EMBEDDER_API_KEY"),
            "openai_base_url": os.getenv("YANDEX_EMBEDDER_BASE_URL"),
            "model": "text-search-doc",  # Base model (combined with folder_id)
            "embedding_dims": 256
        }
    }
}

# Initialize memory with Yandex embeddings
memory = Memory.from_config(config)

# Add memories
messages = [
    {"role": "user", "content": "I love science fiction movies"},
    {"role": "assistant", "content": "Great! Sci-fi is an amazing genre."}
]
result = memory.add(messages, user_id="john")
print(f"Added to memory: {result}")

# Search memories
search_result = memory.search("What genres does John like?", user_id="john")
print(f"Search results: {search_result}")
```

### Direct YandexEmbedder Usage

```python
from ai.embeddings.yandex import YandexEmbedder, YandexEmbedderConfig

# Method 1: Using YandexEmbedderConfig
config = YandexEmbedderConfig(
    api_key="your_api_key",
    base_url="https://your.yandex.endpoint.url",
    folder_id="your_folder_id",
    model="latest",  # Model version
    embedding_dims=256
)

embedder = YandexEmbedder(config)

# Method 2: Using environment variables (config will be auto-loaded)
embedder = YandexEmbedder()  # Will read from YANDEX_EMBEDDER_* env vars

# Get embeddings with different memory actions
doc_text = "This is a document about artificial intelligence and machine learning."
query_text = "What is AI?"

# Document embedding (uses text-search-doc model)
doc_embedding = embedder.embed(doc_text, memory_action="add")
print(f"Document embedding dimensions: {len(doc_embedding)}")

# Query embedding (uses text-search-query model)
query_embedding = embedder.embed(query_text, memory_action="search")
print(f"Query embedding dimensions: {len(query_embedding)}")

# Default embedding (uses text-search-doc for add/update operations)
default_embedding = embedder.embed("Some text")
```

### Advanced Usage: Custom Configuration

```python
from ai.embeddings.yandex import YandexEmbedder, YandexEmbedderConfig

# Custom model configuration
config = YandexEmbedderConfig(
    api_key="your_api_key",
    base_url="https://your.yandex.endpoint.url",
    folder_id="your_folder_id",
    model="latest",
    embedding_dims=256,
    doc_model="text-search-doc",      # Custom document model
    query_model="text-search-query"   # Custom query model
)

embedder = YandexEmbedder(config)

# Batch embedding (process multiple texts)
texts = [
    "First document text",
    "Second document text",
    "Third document text"
]

embeddings = []
for text in texts:
    embedding = embedder.embed(text, memory_action="add")
    embeddings.append(embedding)

print(f"Generated {len(embeddings)} embeddings")
```

### Integration with Settings Module

```python
from core.settings import settings
from ai.embeddings import register_custom_embedders
from mem0 import Memory

# Assuming your settings module has yandex_embedder configuration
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
        "provider": "openai",
        "config": {
            "api_key": settings.yandex_embedder.api_key,
            "openai_base_url": settings.yandex_embedder.base_url,
            "model": settings.yandex_embedder.model_name,
            "embedding_dims": 256
        }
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

## Implementation Details

### Key Files
- [`backend/ai/embeddings/yandex.py`](yandex.py): Main YandexEmbedder implementation
- [`backend/ai/embeddings/__init__.py`](__init__.py): Factory registration and auto-loading
- [`backend/scripts/yandex_embedder_mem0_example.py`](../scripts/yandex_embedder_mem0_example.py): Complete usage example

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

### Error Resolution

**Original Problem:**
```
openai.BadRequestError: Error code: 400 - {'error': {'message': 'Base64 encoding format is not supported', 'type': 'invalid_request_error'}}
```

**Root Cause:**
Yandex's embedding API doesn't support base64 encoding format, but mem0's default OpenAI embedder uses base64 by default.

**Solution:**
```python
response = self.client.embeddings.create(
    input=normalized_text,
    model=model,
    encoding_format="float"  # ← Explicitly set to float format
)
```

**Why This Works:**
- Yandex API requires `encoding_format="float"`
- Default OpenAI behavior is `encoding_format="base64"`
- By specifying `encoding_format="float"`, we get proper float arrays instead of base64 strings

## Testing

Run the example to verify everything works:
```bash
cd backend
uv run python scripts/mem0_example.py
```

Expected output:
```
2025-09-03 19:13:19 | INFO | __main__:mem0_example:main:83 - Added messages to memory: {'results': [{'id': '...', 'memory': 'Planning to watch a movie tonight', 'event': 'ADD'}, ...]}
2025-09-03 19:13:20 | INFO | __main__:mem0_example:main:87 - Search result: {'results': [{'id': '...', 'memory': 'Not a big fan of thriller movies', ...}]}
```

## Troubleshooting

### Common Issues and Solutions

#### 1. **"Vector dimension error: expected dim: 1536, got 256"**
   - **Cause**: Using a collection created with OpenAI embeddings (1536 dimensions) with Yandex embeddings (256 dimensions)
   - **Solution**: Create a new collection with a different name:
     ```python
     "collection_name": "mem0_yandex_256d"  # Use unique name for Yandex
     ```
   - **Alternative**: Delete the existing collection and let mem0 recreate it

#### 2. **"Yandex API key is required"**
   - **Cause**: Missing or incorrect API key configuration
   - **Solutions**:
     - Set environment variable: `export YANDEX_EMBEDDER_API_KEY="your_key"`
     - Add to `.env` file: `YANDEX_EMBEDDER_API_KEY=your_key`
     - Pass directly in config: `"api_key": "your_key"`

#### 3. **"Yandex base URL is required"**
   - **Cause**: Missing base URL for Yandex API endpoint
   - **Solution**: Set `YANDEX_EMBEDDER_BASE_URL` environment variable
   - **Example**: `https://llm.api.cloud.yandex.net/foundationModels/v1/`

#### 4. **"Yandex folder ID is required"**
   - **Cause**: Missing Yandex Cloud folder ID
   - **Solution**: Set `YANDEX_EMBEDDER_FOLDER_ID` environment variable
   - **How to find**: Go to Yandex Cloud Console → Select your folder → Copy the folder ID

#### 5. **"unknown model 'emb://...'"**
   - **Cause**: Incorrect folder ID or model name format
   - **Solutions**:
     - Verify folder ID is correct and accessible
     - Check that the model path format is: `emb://folder_id/model_type/version`
     - Ensure your Yandex Cloud account has access to foundation models

#### 6. **Import Errors**
   - **Cause**: Python path issues or missing dependencies
   - **Solutions**:
     - Add to top of script: `sys.path.insert(0, ".")`
     - Install dependencies: `uv sync`
     - Check that `ai.embeddings` module is accessible

#### 7. **Connection/Timeout Errors**
   - **Cause**: Network issues or API endpoint problems
   - **Solutions**:
     - Check internet connection
     - Verify Yandex Cloud API is accessible
     - Check firewall settings
     - Try different Yandex Cloud region

#### 8. **Authentication Errors**
   - **Cause**: Invalid or expired API key
   - **Solutions**:
     - Regenerate API key in Yandex Cloud Console
     - Check API key permissions
     - Verify key is for the correct folder

### Debug Mode

Enable detailed logging to troubleshoot issues:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Or add debug prints temporarily:
# In YandexEmbedder.__init__
print(f"DEBUG: Initialized with folder_id: {self.folder_id}")
print(f"DEBUG: Using base_url: {self.config.base_url}")

# In _get_model_for_action
print(f"DEBUG: Selected model: {model} for action: {memory_action}")

# In embed method
print(f"DEBUG: Sending request to Yandex API with model: {model}")
```

### Testing Your Setup

Run the diagnostic script to verify everything works:

```bash
cd backend
uv run python scripts/yandex_embedder_mem0_example.py
```

**Expected successful output:**
```
INFO | Added messages to memory: {'results': [...], 'relations': [...]}
INFO | Search result: {'results': [...]}
```

### Getting Help

If you encounter issues not covered here:

1. Check the [Yandex Cloud Foundation Models documentation](https://yandex.cloud/ru/docs/foundation-models/)
2. Verify your Yandex Cloud account setup and permissions
3. Check mem0 documentation for vector store configuration
4. Review the example script for correct usage patterns

## Comparison: Before vs After

### Before (OpenAI Embedder + Yandex)
❌ Base64 encoding error  
❌ Hard-coded 1536 dimensions  
❌ Single model for all operations  
❌ Manual base_url configuration issues  

### After (YandexEmbedder)
✅ Proper float encoding format  
✅ Correct 256 dimensions  
✅ Memory-action aware model selection  
✅ Seamless configuration integration  
✅ No mem0 source code modifications needed  

## License

This implementation follows the same license as the parent project.