# Backend - Career Coach AI

This folder contains the backend code for the **Career Coach AI Companion** - an intelligent career development platform built for the Yandex High Education AI Hackathon. The system analyzes job market data, conducts personalized career assessments, and generates development plans using advanced AI technologies.

# Technology Stack

- **Language**: Python 3.11+
- **Package Management**: uv for fast, reliable dependency management
- **AI Services**:
  - YandexGPT for conversational career coaching and assessment
  - Yandex Embedder for semantic search and skills matching (256 dimensions) - see [`ai/embeddings/README.md`](ai/embeddings/README.md) for integration details
  - LangChain/LangGraph for career assessment workflows and agent orchestration
- **Career Data Processing**:
  - Job vacancy parsing from HH.ru, Career.Habr, Yandex Job
  - Skills matrix analysis and competency mapping
  - Salary data aggregation and market intelligence
- **Databases**:
  - PostgreSQL for user profiles and career assessment data
  - Qdrant for vector storage of skills and job requirements
  - Neo4j for career path modeling and professional relationships
  - ClickHouse for analytics and market trend analysis
- **Infrastructure**:
  - Docker Compose for container orchestration
  - MinIO for storing career documents and resources
  - Redis for caching job market data and user sessions
- **Monitoring & Tracing**:
  - LangFuse for AI coaching session observability and tracing
  - Structured logging with aiologger for career assessment analytics
- **Development Tools**:
  - ruff for linting and code formatting
  - pytest for testing career coaching logic

# Project structure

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

# Development Setup

1. Navigate to the `backend` directory:
```bash
cd backend
```

2. Install [uv](https://docs.astral.sh/uv/getting-started/installation/#installation-methods) if you haven't done so already:
```bash
pip install uv
```

3. Sync dev dependencies:
```bash
uv sync --dev
```

4. Copy `.env.example` to `.env` and update the environment variables as needed:
```bash
cp .env.example .env
```

5. **Set up your Yandex Cloud credentials** (see detailed instructions in `.env.example` and [`ai/embeddings/README.md`](ai/embeddings/README.md)):
   ```bash
   # Copy the example file
   cp .env.example .env

   # Edit the .env file with your Yandex Cloud credentials
   # Follow the step-by-step guide in .env.example for obtaining API keys
   # See ai/embeddings/README.md for complete environment variable reference
   ```

6. **Start supporting services** (optional, for full functionality):
   ```bash
   # Start all services defined in docker-compose
   docker-compose up -d

   # Or start individual services as needed:
   # docker-compose up -d postgres qdrant neo4j
   ```

## How to use YandexGPT with LangChain
Check out example [`scripts/yandex_gpt_langchain_example.py`](scripts/yandex_gpt_langchain_example.py) for a basic usage. For more info, refer to [LangChain YandexGPT docs](https://python.langchain.com/docs/integrations/llms/yandex/) and [Yandex Cloud foundation models docs](https://yandex.cloud/ru/docs/foundation-models/).

## How to use YandexGPT with LangGraph

Check out example [`backend/scripts/langgraph_with_langfuse_tracing_example.py`](backend/scripts/langgraph_with_langfuse_tracing_example.py) for a basic usage. For more info, refer to [LangGraph docs](https://langchain-ai.github.io/langgraph/tutorials/introduction/) and [Yandex Cloud's AI agent guide](https://yandex.cloud/ru/docs/foundation-models/tutorials/create-ai-agent-function). It worth to mention that due to lack of tools support in langchain_community's YandexGPT wrappers, we are using ChatOpenAI wrapper over YandexGPT openai-like api.

## How to use LangGraph Memory with PostgreSQL Checkpointer

LangGraph supports memory persistence through checkpointers, allowing agents to maintain conversation history and state across interactions. This project uses PostgreSQL as the backend for LangGraph's checkpointer, enabling reliable memory storage.

### Key Features
- ✅ **Persistent Memory**: Conversations and agent state are stored in PostgreSQL
- ✅ **Shared PostgreSQL Container**: The setup uses a single PostgreSQL container that hosts multiple databases, including the LangGraph checkpointer database and others for services like LangFuse
- ✅ **Thread-based Memory**: Each conversation thread maintains its own memory context
- ✅ **Async Support**: Uses async PostgreSQL connections for optimal performance

### Quick Start

1. **Set up PostgreSQL environment variables** in your `.env` file:
   ```bash
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your_password
   LANGGRAPH_CHECKPOINTER_POSTGRES_DB=langgraph_checkpointer
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5433
   ```

2. **Run the example script** to see memory in action:
   ```bash
   uv run python scripts/langgraph_with_checkpointer_example.py
   ```

3. **For detailed implementation**, see [`scripts/langgraph_with_checkpointer_example.py`](scripts/langgraph_with_checkpointer_example.py).

The example demonstrates how the agent remembers previous interactions within the same thread, showcasing the memory persistence capabilities.

## How to use Yandex Embeddings with mem0

The project includes a custom YandexEmbedder that integrates seamlessly with mem0's memory management system, resolving the "Base64 encoding format is not supported" error that occurs when using standard OpenAI embedders with Yandex's API.

### Key Features
- ✅ **Fixed Base64 encoding error** by explicitly setting `encoding_format="float"`
- ✅ **Memory-action aware embeddings** (different models for add/search operations)
- ✅ **Seamless mem0 integration** without modifying the original source code
- ✅ **Automatic configuration** from environment variables via settings
- ✅ **Production-ready** with comprehensive error handling

### Quick Start

1. **Set up environment variables** in your `.env` file (see [`ai/embeddings/README.md`](ai/embeddings/README.md) for complete list):
   ```bash
   # Required Yandex credentials
   YANDEX_EMBEDDER_API_KEY=your_yandex_api_key
   YANDEX_EMBEDDER_BASE_URL=https://llm.api.cloud.yandex.net/v1
   YANDEX_EMBEDDER_FOLDER_ID=your_yandex_folder_id

   # Vector store for embeddings
   QDRANT_HOST=localhost
   QDRANT_PORT=6333
   ```

2. **Check out the complete working example**:
   ```bash
   uv run python scripts/yandex_embedder_mem0_example.py
   ```

3. **For comprehensive documentation, configuration details, and advanced usage**, see [`ai/embeddings/README.md`](ai/embeddings/README.md).

The YandexEmbedder automatically registers with mem0 when imported, so you can use it by simply configuring mem0 with the "openai" provider (it will be automatically replaced with the YandexEmbedder). All configuration is handled automatically through the settings system - no manual config building required.

## How to trace your agentic workflow using LangFuse

Check out example [`backend/scripts/langgraph_with_langfuse_tracing_example.py`](backend/scripts/langgraph_with_langfuse_tracing_example.py) for basic tracing setup. Before starting this script make sure to set up LangFuse-related `.env` variables, start docker-compose for with langfuse services and obtain secret and public keys, then set them in the `.env` file. Here is step-by step guide:

1. Set up LangFuse-related `.env` variables:
   - Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   - Update the `.env` file with your LangFuse credentials.

2. Start Docker Compose for LangFuse services:
```bash
docker-compose up -d
```

3. Obtain LangFuse secret and public keys:
   - Go to the LangFuse UI (http://localhost:3000) and create a project.
   - Copy the public and secret keys and paste them into the `.env` file.

4. Use obtained keys in your local setup or for tracing from docker container of backend app.

Refer to [LangFuse integration with LangChain and LangGraph documentation](https://langfuse.com/integrations/frameworks/langchain) for more information.

# Deployment setup

1. Ensure you have Docker installed on your machine.

2. Copy `.env.example` to `.env` and update the environment variables as needed (make sure to set urls relative to docker container names). See [`ai/embeddings/README.md`](ai/embeddings/README.md) for complete environment variable reference:
```bash
cp .env.example .env
```

3. Run docker compose:
```bash
docker compose up --build
```

# Project linting rules

The project uses [ruff](https://github.com/astral-sh/ruff) for linting and formatting. The configuration is defined in the `pyproject.toml` file. To ensure consistent code style, please run the linter before committing changes.

1. To run linter:
```bash
uv run ruff check
```

2. To format code:
```bash
uv run ruff format
```

# Project dependency management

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
