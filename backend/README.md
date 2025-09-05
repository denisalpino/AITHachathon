# Backend - Career Coach AI

This folder contains the backend code for the **Career Coach AI Companion** - an intelligent career development platform built for the Yandex High Education AI Hackathon. The system analyzes job market data, conducts personalized career assessments, and generates development plans using advanced AI technologies.

## Table of Contents

- [Technology Stack](#technology-stack)
- [Project structure](#project-structure)
- [Development Setup](#development-setup)
- [Development tips](#development-tips)
  - [How to use YandexGPT with LangChain](#how-to-use-yandexgpt-with-langchain)
  - [How to use YandexGPT with LangGraph](#how-to-use-yandexgpt-with-langgraph)
  - [How to use LangGraph Memory with PostgreSQL Checkpointer](#how-to-use-langgraph-memory-with-postgresql-checkpointer)
  - [How to use Yandex Embeddings with mem0](#how-to-use-yandex-embeddings-with-mem0)
  - [How to trace your agentic workflow using LangFuse](#how-to-trace-your-agentic-workflow-using-langfuse)
- [Linting and formatting](#linting-and-formatting)
- [Dependency management](#dependency-management)

## Technology Stack

- **python3.12** - Core programming language
- **pydantic-settings** - Configuration management
- **LangChain** - LLM orchestration and agent framework
- **LangGraph** - Agentic workflow management
- **LangFuse** - Observability and tracing for LLM applications
- **mem0** - Memory management and vector storage abstraction
- **YandexGPT** - Foundation models for text generation and embeddings
- **PostgreSQL** - Relational database for structured data
- **Qdrant** - Vector database for embeddings storage
- **Neo4j** - Graph database for relationship data
- **MinIO** - Object storage for files and media
- **ClickHouse** - Analytics database for event tracking
- **Docker & Docker Compose** - Containerization and orchestration

## Project structure

```plaintext
backend/
├── ai/                          # AI services and integrations
│   └── embeddings/              # Custom embedding implementations
│       ├── __init__.py         # Auto-registration with mem0
│       ├── yandex.py           # YandexEmbedder implementation
│       └── README.md           # Comprehensive embedding documentation with examples
├── core/                        # Core utilities and configuration
│   ├── __init__.py             # Core module documentation
│   ├── settings.py             # Pydantic-based configuration
│   └── logging.py              # Async logging setup
├── scripts/                     # Example scripts and utilities
│   ├── yandex_embedder_openai_example.py    # Direct OpenAI API usage
│   ├── yandex_gpt_langchain_example.py      # LangChain integration
│   ├── yandex_embedder_mem0_example.py      # mem0 integration
│   └── langgraph_with_checkpointer_example.py # Memory persistence
├── volumes/                     # Docker volume mounts for data persistence
│   ├── postgres/               # PostgreSQL data
│   ├── qdrant/                 # Vector database storage
│   ├── neo4j/                  # Graph database storage
│   ├── minio/                  # Object storage
│   └── clickhouse/             # Analytics database
├── docker-compose.yaml         # Multi-service orchestration
├── dockerfile                  # Backend service containerization
├── pyproject.toml              # Python project configuration
├── uv.lock                     # Dependency lock file
├── .env.example               # Environment variables template
├── README.md                   # This documentation
└── notebooks/                  # Jupyter notebooks (if any)
```

## Development Setup

1. Navigate to the `backend` directory:
```bash
cd backend
```

2. Install [uv](https://docs.astral.sh/uv/getting-started/installation/#installation-methods) if you haven't done so already:
```bash
pip install uv
```

3. Sync dependencies:
```bash
uv sync
```

4. Copy `.env.example` to `.env` and update the environment variables as needed:
```bash
cp .env.example .env
# Edit .env to set your configurations
```

6. **Start supporting services** (optional, for full functionality):
```bash
# Run from the project root directory
docker compose up -d
```

## Development tips

### How to use YandexGPT with LangChain

1. Check out example [`scripts/yandex_gpt_langchain_example.py`](scripts/yandex_gpt_langchain_example.py) for a basic example of using YandexGPT with LangChain

2. For more info, refer to [LangChain YandexGPT docs](https://python.langchain.com/docs/integrations/llms/yandex/) and [Yandex Cloud foundation models docs](https://yandex.cloud/ru/docs/foundation-models/)

### How to use YandexGPT with LangGraph

1. Check out example [`backend/scripts/langgraph_with_langfuse_tracing_example.py`](backend/scripts/langgraph_with_langfuse_tracing_example.py) for a basic example of using YandexGPT with LangGraph

2. For more info, refer to [LangGraph docs](https://langchain-ai.github.io/langgraph/tutorials/introduction/) and [Yandex Cloud's AI agent guide](https://yandex.cloud/ru/docs/foundation-models/tutorials/create-ai-agent-function). It worth to mention that due to lack of tools support in langchain_community's YandexGPT wrappers, we are using ChatOpenAI wrapper over YandexGPT openai-like api

### How to use LangGraph Memory with PostgreSQL Checkpointer

LangGraph supports memory persistence through checkpointers, allowing agents to maintain conversation history and state across interactions. This project uses PostgreSQL as the backend for LangGraph's checkpointer, enabling reliable memory storage.

#### Quick Start

1. **Set up PostgreSQL environment variables** in your `.env` file

2. **Run docker-compose** to start the PostgreSQL service:
```bash
docker-compose up -d postgres
```

3. **Run the example script** to see memory in action:
```bash
uv run python scripts/langgraph_with_checkpointer_example.py
```

4. **For detailed implementation**, see [`scripts/langgraph_with_checkpointer_example.py`](scripts/langgraph_with_checkpointer_example.py).

### How to use Yandex Embeddings with mem0

The project includes a custom YandexEmbedder that integrates seamlessly with mem0's memory management system, resolving the "Base64 encoding format is not supported" error that occurs when using standard OpenAI embedders with Yandex's API.

#### Quick Start

1. **Set up environment variables** in your `.env` file

2. **Run docker-compose** to start supporting services:
```bash
docker-compose up -d qdrant neo4j
```

3. **Check out the complete working example**:
```bash
uv run python scripts/yandex_embedder_mem0_example.py
```

4. **For comprehensive documentation, configuration details, and advanced usage**, see [`ai/embeddings/README.md`](ai/embeddings/README.md).

### How to trace your agentic workflow using LangFuse

### Quick Start

1. Set up LangFuse-related `.env` variables:
- Copy `.env.example` to `.env`:
```bash
cp .env.example .env
# Edit .env to set your configurations
```

2. Start Docker Compose for LangFuse services:
```bash
docker-compose up -d langfuse-web langfuse-worker
```

3. Obtain LangFuse secret and public keys:
   - Go to the LangFuse UI (http://localhost:3000) and create a project.
   - Copy the public and secret keys and paste them into the `.env` file.

4. Use obtained keys in your local setup or for tracing from docker container of backend app. [`backend/scripts/langgraph_with_langfuse_tracing_example.py`](backend/scripts/langgraph_with_langfuse_tracing_example.py) contains a complete working example of using LangGraph with LangFuse tracing. To run the example:
```bash
uv run python scripts/langgraph_with_langfuse_tracing_example.py
```

5. Refer to [LangFuse integration with LangChain and LangGraph documentation](https://langfuse.com/integrations/frameworks/langchain) for more information.

## Linting and formatting

The project uses [ruff](https://github.com/astral-sh/ruff) for linting and formatting. The configuration is defined in the `pyproject.toml` file. To ensure consistent code style, please run the linter before committing changes.

1. To run linter:
```bash
uv run ruff check
```

2. To format code:
```bash
uv run ruff format
```

## Dependency management

The project uses [uv](https://docs.astral.sh/uv/) for dependency management. Dependencies are defined in the `pyproject.toml` file. To manage dependencies, use the following commands:

1. To install all dependencies:
```bash
uv sync
```

2. To add a new dependency:
```bash
uv add <package-name>
```

3. To add a development dependency (wont be included in production build):
```bash
uv add <package-name> --dev
```

4. To remove a dependency:
```bash
uv remove <package-name>
```
