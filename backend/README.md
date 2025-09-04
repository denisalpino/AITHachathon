# Backend

This folder contains the backend code for the project, which is built using ...

# Technology stack

...

# Project structure

```plaintext
.
├── docker-compose.yaml # Docker Compose file for orchestrating backend services
├── dockerfile # Dockerfile for building the backend service
├── notebooks # Jupyter notebooks for data analysis or exploration
├── pyproject.toml # Project configuration file
├── README.md # Documentation for the backend service
├── scripts # Utility scripts for various tasks
├── uv.lock # Lock file for uv dependencies
...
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

...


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
- ✅ **Proper Yandex API integration** with correct model naming and configuration

### Quick Start

1. **Set up environment variables** in your `.env` file:
   ```bash
   YANDEX_EMBEDDER_API_KEY=your_yandex_api_key
   YANDEX_EMBEDDER_BASE_URL=https://your.yandex.endpoint.url
   YANDEX_EMBEDDER_FOLDER_ID=your_yandex_folder_id
   ```

2. **Check out the example script** for basic usage:
   ```bash
   uv run python scripts/yandex_embedder_mem0_example.py
   ```

3. **For detailed documentation and advanced usage**, see [`ai/embeddings/README.md`](ai/embeddings/README.md).

The YandexEmbedder automatically registers with mem0 when imported, so you can use it by simply configuring mem0 with the "openai" provider (it will be automatically replaced with the YandexEmbedder).

## How to trace you agentic workflow using LangFuse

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

2. Copy `.env.example` to `.env` and update the environment variables as needed (make sure to set urls relative to docker container names):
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
