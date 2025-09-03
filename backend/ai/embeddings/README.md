# YandexEmbedder for mem0 Integration

This module provides a custom YandexEmbedder that seamlessly integrates with mem0's memory management system, enabling the use of Yandex's embedding API while resolving the "Base64 encoding format is not supported" error.

## Problem Solved

The original issue occurred because mem0's built-in OpenAI embedder doesn't specify the `encoding_format` parameter, defaulting to base64 encoding which Yandex's API doesn't support. This custom implementation:

✅ **Fixed the Base64 encoding error** by explicitly setting `encoding_format="float"`  
✅ **Supports memory-action aware embeddings** (different models for add/search operations)  
✅ **Integrates seamlessly with mem0** without modifying the original source code  
✅ **Handles Yandex-specific model naming** and configuration  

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
```bash
YANDEX_EMBEDDER_API_KEY=your_yandex_api_key
YANDEX_EMBEDDER_BASE_URL=https://your.yandex.endpoint.url
YANDEX_EMBEDDER_FOLDER_ID=your_yandex_folder_id
```

### mem0 Configuration
```python
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "mem0_yandex_256d",
            "embedding_model_dims": 256  # Important: Yandex uses 256 dimensions
        }
    },
    "embedder": {
        "provider": "openai",  # Use "openai" provider (monkey-patched to YandexEmbedder)
        "config": {
            "api_key": "your_api_key",
            "openai_base_url": "your_base_url",
            "model": "model_name",
            "embedding_dims": 256
        }
    },
    # ... other config
}
```

## Usage Examples

### Basic Usage
```python
import sys
sys.path.insert(0, ".")

from mem0 import Memory
from core.settings import settings
from core.embeddings import register_custom_embedders  # Auto-registers YandexEmbedder

# Set environment variables
import os
os.environ["YANDEX_EMBEDDER_API_KEY"] = settings.yandex_embedder.api_key
os.environ["YANDEX_EMBEDDER_BASE_URL"] = settings.yandex_embedder.base_url  
os.environ["YANDEX_EMBEDDER_FOLDER_ID"] = settings.yandex_embedder.folder_id

# Configure mem0 with Yandex embeddings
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
        "provider": "openai",  # Monkey-patched to YandexEmbedder
        "config": {
            "api_key": settings.yandex_embedder.api_key,
            "openai_base_url": settings.yandex_embedder.base_url,
            "model": settings.yandex_embedder.model_name,
            "embedding_dims": 256
        }
    }
}

# Use normally
memory = Memory.from_config(config)
result = memory.add("I love science fiction movies", user_id="john")
search_result = memory.search("What genres does John like?", user_id="john")
```

### Direct YandexEmbedder Usage
```python
from core.embeddings.yandex import YandexEmbedder, YandexEmbedderConfig

# Configure embedder
config = YandexEmbedderConfig(
    api_key="your_api_key",
    base_url="your_base_url", 
    folder_id="your_folder_id",
    model="latest",
    embedding_dims=256
)

# Create embedder
embedder = YandexEmbedder(config)

# Get embeddings with different actions
doc_embedding = embedder.embed("Document text", memory_action="add")      # Uses text-search-doc
query_embedding = embedder.embed("Search query", memory_action="search")  # Uses text-search-query
```

## Implementation Details

### Key Files
- [`backend/core/embeddings/yandex.py`](yandex.py): Main YandexEmbedder implementation
- [`backend/core/embeddings/__init__.py`](__init__.py): Factory registration and auto-loading
- [`backend/scripts/mem0_example.py`](../scripts/mem0_example.py): Complete usage example

### Model Selection Logic
```python
def _get_model_for_action(self, memory_action):
    if memory_action == "search":
        model_type = "text-search-query"  # For search operations
    else:  # "add", "update", or None
        model_type = "text-search-doc"    # For document operations
    
    return f"emb://{self.folder_id}/{model_type}/{self.base_model_version}"
```

### Error Resolution
The original error:
```
openai.BadRequestError: Error code: 400 - {'error': {'message': 'Base64 encoding format is not supported', 'type': 'invalid_request_error'}}
```

Was fixed by:
```python
response = self.client.embeddings.create(
    input=normalized_text,
    model=model,
    encoding_format="float"  # ← This fixes the Base64 error!
)
```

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

### Common Issues

1. **"Vector dimension error: expected dim: 1536, got 256"**
   - **Solution**: Use a new collection name or ensure `embedding_model_dims: 256` in vector store config

2. **"Yandex API key is required"**
   - **Solution**: Set `YANDEX_EMBEDDER_API_KEY` environment variable or pass in config

3. **"unknown model 'emb://...'"** 
   - **Solution**: Verify `folder_id` and ensure model name format is correct

4. **Import errors**
   - **Solution**: Ensure `sys.path.insert(0, ".")` is at the top of your script

### Debug Mode
To enable debug output, temporarily add print statements:
```python
# In yandex.py __init__ method
print(f"DEBUG: YandexEmbedder initialized with folder_id: {self.folder_id}")

# In _get_model_for_action method  
print(f"DEBUG: Using model: {full_model} for action: {memory_action}")
```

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