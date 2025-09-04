# 🤖 AITHachathon

An AI-powered application built for the AI Hackathon, featuring advanced conversational AI capabilities with memory persistence, semantic search, and multi-modal AI integrations.

## 🌟 Overview

This project demonstrates a modern AI application architecture that combines:
- **Conversational AI** using YandexGPT for natural language processing
- **Semantic Search** with Yandex Embeddings and vector databases
- **Memory Management** using mem0 for persistent conversation context
- **Agent Orchestration** with LangGraph for complex task execution
- **Multi-database Architecture** supporting PostgreSQL, Qdrant, Neo4j, and ClickHouse
- **Tracing & Monitoring** with LangFuse for AI observability

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   External      │
│   (Planned)     │    │   (Python)      │◄──►│   Services      │
│                 │    │                 │    │                 │
│ • Not Implemented│    │ • AI Services   │    │ • Yandex Cloud  │
│ • Future UI     │    │ • LangGraph     │    │ • LangFuse      │
│ • API Ready     │    │ • Memory Mgmt   │    │ • Vector DBs    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                   ┌─────────────────┐
                   │   Databases     │
                   │                 │
                   │ • PostgreSQL    │
                   │ • Qdrant        │
                   │ • Neo4j         │
                   │ • ClickHouse    │
                   │ • Redis         │
                   │ • MinIO         │
                   └─────────────────┘
```

## 📁 Project Structure

```
AITHachathon/
├── backend/                    # Python backend application (IMPLEMENTED)
│   ├── ai/                     # AI services and integrations
│   ├── core/                   # Core utilities and configuration
│   ├── scripts/                # Example scripts and utilities
│   ├── volumes/                # Docker volume mounts
│   ├── docker-compose.yaml     # Backend services orchestration
│   ├── pyproject.toml          # Python dependencies
│   └── README.md              # Backend documentation
├── frontend/                   # Frontend application (PLANNED - Not Implemented)
│   ├── docker-compose.yaml     # Frontend service configuration (commented out)
│   ├── dockerfile             # Frontend container build (placeholder)
│   ├── .env.example           # Environment template (placeholder)
│   └── README.md              # Frontend planning documentation
├── docker-compose.yaml         # Main orchestration file (includes backend only)
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose**: For containerized deployment
- **Yandex Cloud Account**: For AI services (optional for basic setup)
- **Git**: For cloning the repository

### Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd AITHachathon
   ```

2. **Set up environment variables:**
   ```bash
   # Backend configuration
   cp backend/.env.example backend/.env
   # Edit backend/.env with your credentials

   # Frontend configuration (if applicable)
   cp frontend/.env.example frontend/.env
   # Edit frontend/.env with your settings
   ```

3. **Start all services:**
   ```bash
   docker-compose up --build
   ```

4. **Access the services:**
   - Backend API: http://localhost:8000 (if exposed by backend service)
   - LangFuse UI: http://localhost:3000 (for AI tracing and monitoring)
   - Database services: Various ports as configured in backend/docker-compose.yaml
   - **Note**: Frontend is not implemented yet - see [Backend Documentation](backend/README.md) for API usage

## 🛠️ Development Setup

### Backend Development

```bash
cd backend

# Install uv package manager (if not installed)
pip install uv

# Install dependencies
uv sync --dev

# Set up environment
cp .env.example .env
# Edit .env with your configuration

# Run example scripts
uv run python scripts/yandex_gpt_langchain_example.py
```

### Frontend Development

**Note**: The frontend is currently in planning phase and not implemented yet.

```bash
cd frontend

# Currently only contains:
# - Docker configuration templates
# - Environment variable templates
# - Planning documentation

# See frontend/README.md for future implementation plans
```

## 🔧 Configuration

### Environment Variables

The application uses environment variables for configuration. Key settings include:

#### Yandex Cloud (AI Services)
```bash
# Required for AI functionality
YANDEX_GPT_API_KEY=your_yandex_api_key
YANDEX_EMBEDDER_API_KEY=your_yandex_api_key
YANDEX_GPT_FOLDER_ID=your_folder_id
YANDEX_EMBEDDER_FOLDER_ID=your_folder_id
```

#### Database Configuration
```bash
# PostgreSQL (shared container)
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5433

# Qdrant (vector database)
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Neo4j (graph database)
NEO4J_HOST=localhost
NEO4J_BOLT_PORT=7687
```

#### Monitoring & Tracing
```bash
# LangFuse (AI observability)
LANGFUSE_PUBLIC_KEY=pk-lf-your-key
LANGFUSE_SECRET_KEY=sk-lf-your-key
LANGFUSE_HOST=localhost
LANGFUSE_PORT=3000
```

See [backend/.env.example](backend/.env.example) for complete configuration options.

## 🎯 Key Features

### 🤖 AI Capabilities
- **Conversational AI**: Natural language processing with YandexGPT
- **Semantic Search**: Vector-based search with 256-dimensional embeddings
- **Memory Management**: Persistent conversation context with mem0
- **Agent Orchestration**: Complex task execution with LangGraph

### 🗄️ Data Management
- **Multi-Database Support**: PostgreSQL, Qdrant, Neo4j, ClickHouse
- **Vector Storage**: High-performance similarity search
- **Graph Relationships**: Knowledge graph capabilities
- **Analytics**: Real-time data processing and insights

### 📊 Monitoring & Observability
- **AI Tracing**: Complete request/response tracking with LangFuse
- **Performance Metrics**: Response times and usage analytics
- **Error Tracking**: Comprehensive error logging and debugging
- **Real-time Dashboards**: Visual monitoring interfaces

## 📚 Documentation

- **[Backend Documentation](backend/README.md)**: Detailed backend setup and API reference
- **[Frontend Documentation](frontend/README.md)**: Frontend development and deployment guide
- **[AI Integration Guide](backend/ai/embeddings/README.md)**: Yandex AI services integration
- **[Environment Setup](backend/.env.example)**: Complete configuration reference

## 🐳 Docker Services

The application runs multiple services via Docker Compose:

| Service | Purpose | Default Port | Status |
|---------|---------|--------------|--------|
| Backend | Python API & AI services | 8000 | ✅ Active |
| PostgreSQL | Relational database | 5433 | ✅ Active |
| Qdrant | Vector database | 6333 | ✅ Active |
| Neo4j | Graph database | 7474/7687 | ✅ Active |
| ClickHouse | Analytics database | 8123/9000 | ✅ Active |
| MinIO | Object storage | 9000/9001 | ✅ Active |
| Redis | Caching & sessions | 6379 | ✅ Active |
| LangFuse | AI tracing & monitoring | 3000 | ✅ Active |
| Frontend | User interface | TBD | ❌ Not Implemented |

## 🔍 Example Usage

### Basic AI Conversation
```python
# See backend/scripts/yandex_gpt_langchain_example.py
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    api_key="your_yandex_key",
    base_url="https://llm.api.cloud.yandex.net/v1",
    model_name="yandexgpt-lite"
)

response = llm.invoke("What is artificial intelligence?")
print(response.content)
```

### Memory-Persistent Agent
```python
# See backend/scripts/langgraph_with_checkpointer_example.py
from mem0 import Memory

config = {
    "vector_store": {"provider": "qdrant", "config": {...}},
    "embedder": {"provider": "openai", "config": {...}},
    "llm": {"provider": "openai", "config": {...}}
}

memory = Memory.from_config(config)
# Agent maintains conversation history across sessions
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and add tests
4. Run linting: `cd backend && uv run ruff check`
5. Format code: `uv run ruff format`
6. Commit your changes: `git commit -am 'Add new feature'`
7. Push to the branch: `git push origin feature/your-feature`
8. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Yandex Cloud** for AI foundation models and embeddings
- **LangChain** for LLM orchestration framework
- **mem0** for memory management system
- **LangGraph** for agent workflow orchestration
- **LangFuse** for AI observability platform

## 📞 Support

For questions, issues, or contributions:
- Create an issue in the GitHub repository
- Check the documentation in [backend/README.md](backend/README.md)
- Review example scripts in [backend/scripts/](backend/scripts/)

---

**Happy Hacking! 🚀**
