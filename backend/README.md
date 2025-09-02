# Backend

This folder contains the backend code for the project, which is built using Python and FastAPI. It includes the main application logic, API endpoints, and database interactions.

# Technology stack

- **Python**: The primary programming language used for the backend.
- **FastAPI**: A modern, fast (high-performance) web framework for building APIs
- **Uvicorn**: An ASGI server for running FastAPI applications.
- **UV**: A tool for managing Python dependencies and virtual environments.
- **Pytest**: A testing framework for writing and running tests.
- **Ruff**: A linter and formatter for Python code, used to ensure code quality and consistency.
- **Sphinx**: A documentation generator for Python projects.
- **Docker**: Containerization platform for deploying the application.
- **Docker Compose**: Tool for defining and running multi-container Docker applications.

# Project structure

```plaintext
.
├── app # FastAPI application code
│   ├── __init__.py
│   └── main.py
├── calculator # Example module for calculator functionality
│   ├── calculator.py
│   └── __init__.py
├── core # Core application settings and utilities
│   ├── __init__.py
│   ├── logging.py
│   └── settings.py
├── docs # Documentation files
│   ├── conf.py # Sphinx configuration file
│   ├── api # Programmatic API documentation
│   ├── index.rst # Main documentation index file
│   ├── quickstart.rst # Quickstart guide for the backend service
│   ├── app.rst # Documentation for the FastAPI application
│   ├── calculator.rst # Documentation for the calculator module
│   └── core.rst # Documentation for core utilities
├── docker-compose.yaml # Docker Compose file for orchestrating backend services
├── dockerfile # Dockerfile for building the backend service
├── notebooks # Jupyter notebooks for data analysis or exploration
├── pyproject.toml # Project configuration file
├── README.md # Documentation for the backend service
├── scripts # Utility scripts for various tasks
├── tests # Unit and integration tests
│   ├── app # Tests for the FastAPI application
│   └── calculator # Tests for the calculator module
└── uv.lock # Lock file for uv dependencies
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

5. To run the FastAPI application:
```bash
uv run uvicorn app.main:app --reload
```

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
