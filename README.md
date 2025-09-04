# 🎯 Career Coach AI Companion

An intelligent career development platform that helps users design their professional trajectory by analyzing market demands and providing personalized growth recommendations.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Job Market    │
│   (Planned)     │◄──►│   (Python)      │◄──►│   Data Sources  │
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
- **Yandex Cloud Account**: For AI services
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

# Frontend configuration
cp frontend/.env.example frontend/.env
# Edit frontend/.env with your settings
```

- Refer to the `.env.example` files in both `backend` and `frontend` directories for variable descriptions.
- Refer to [Backend Documentation](backend/README.md) and [Frontend Documentation](frontend/README.md) for detailed configuration instructions.

3. **Start all services:**
```bash
docker-compose up --build
```

<!-- 4. **Access the services:** -->
<!-- TODO: Add actual URLs once frontend is implemented -->

## 🛠️ Development Setup

Refer to [Backend Documentation](backend/README.md) and [Frontend Documentation](frontend/README.md) for detailed development instructions.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and add tests
4. Run linting: `cd backend && uv run ruff check`
5. Format code: `uv run ruff format`
6. Commit your changes: `git commit -am 'Add new feature'`
7. Push to the branch: `git push origin feature/your-feature`
8. Submit a pull request

## 🙏 Acknowledgments

- **Yandex Cloud** for AI foundation models and embeddings
- **LangChain** for LLM orchestration framework
- **mem0** for memory management system
- **LangGraph** for agent workflow orchestration
- **LangFuse** for AI observability platform

---

**Happy Hacking! 🚀**
