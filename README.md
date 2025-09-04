# 🎯 Career Coach AI Companion

**Yandex High Education AI Hackathon Project**

An intelligent career development platform that helps users design their professional trajectory by analyzing market demands and providing personalized growth recommendations.

## 🌟 Overview

This AI-powered career coaching system combines advanced technologies to create personalized career development plans:

- **Market Intelligence**: Analyzes job vacancies from HH, Career.Habr, Yandex Job, and other platforms
- **Career Mapping**: Builds comprehensive professional landscapes with roles, skills, technologies, and salary data
- **Personalized Coaching**: 3-stage conversational assessment to understand user context and goals
- **Development Planning**: Creates 1-2 year growth plans with courses, projects, and skill-building activities
- **Real-time Recommendations**: Suggests relevant job openings and career transitions

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Job Market    │
│   (Planned)     │    │   (Python)      │◄──►│   Data Sources   │
│                 │    │                 │    │                 │
│ • Career UI     │    │ • Career Coach  │    │ • HH.ru         │
│ • Interview Flow│    │ • AI Assessment │    │ • Career.Habr   │
│ • Progress Viz  │    │ • Plan Generator│    │ • Yandex Job    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                               │
                               ▼
                    ┌─────────────────┐
                    │   Career Data   │
                    │   & Analytics   │
                    │                 │
                    │ • Skills Matrix │
                    │ • Salary Data   │
                    │ • Career Paths  │
                    │ • Course Recs   │
                    │ • Job Matching  │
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

### 🤖 Career Coaching AI
- **3-Stage Interview Process**: Assess current position, goals, and competency levels
- **Personalized Career Mapping**: Build professional trajectories with roles, skills, technologies
- **Market Intelligence**: Analyze job vacancies from HH, Career.Habr, Yandex Job platforms
- **Development Planning**: Create 1-2 year growth plans with courses and skill-building activities

### 🗄️ Career Data Analytics
- **Skills Matrix**: Comprehensive mapping of hard/soft skills and competencies
- **Salary Intelligence**: Real-time salary data analysis and market positioning
- **Career Path Modeling**: Professional progression trajectories and transition recommendations
- **Course Recommendations**: Curated learning paths and educational resources

### 📊 Job Market Integration
- **Vacancy Analysis**: Automated parsing and analysis of job postings
- **Competency Matching**: Compare user skills with market requirements
- **Real-time Recommendations**: Suggest relevant job openings and career transitions
- **Industry Insights**: Trends analysis and market demand forecasting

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

### Career Assessment Interview
```python
# See backend/scripts/yandex_gpt_langchain_example.py
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate

# Initialize YandexGPT for career coaching
llm = ChatOpenAI(
    api_key="your_yandex_key",
    base_url="https://llm.api.cloud.yandex.net/v1",
    model_name="yandexgpt-lite"
)

# Stage 1: Assess current position and experience
template = "Based on this experience: {experience}, what career level would you assess?"
prompt = PromptTemplate.from_template(template)
chain = prompt | llm

response = chain.invoke("5 years as Python developer, led 3 projects")
print(f"Career Assessment: {response.content}")
```

### Skills Gap Analysis
```python
# See backend/scripts/langgraph_with_checkpointer_example.py
from mem0 import Memory

# Configure memory for career development tracking
config = {
    "vector_store": {"provider": "qdrant", "config": {"host": "localhost", "port": 6333}},
    "embedder": {"provider": "openai", "config": {"api_key": "your_yandex_key"}},
    "llm": {"provider": "openai", "config": {"api_key": "your_yandex_key"}}
}

memory = Memory.from_config(config)

# Analyze skills gap for career transition
current_skills = ["Python", "Django", "PostgreSQL"]
target_role = "Data Scientist"
required_skills = ["Python", "Pandas", "Scikit-learn", "SQL", "Statistics"]

gaps = set(required_skills) - set(current_skills)
print(f"Skills to develop: {list(gaps)}")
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
