# Tests for SQLAlchemy Models

This directory contains tests for the SQLAlchemy models created from Pydantic models.

## Setup

### 1. Environment Variables

Copy the example environment file and configure database settings:

```bash
cd backend
cp .env.example .env
```

Edit `.env` and set the following variables (minimum required for tests):

```bash
# App PostgreSQL Database (used by tests)
APP_POSTGRES_DB=your_app_db_name
APP_POSTGRES_USER=your_app_db_user
APP_POSTGRES_PASSWORD=your_app_db_password
APP_POSTGRES_HOST=localhost
APP_POSTGRES_PORT=5432

# Shared PostgreSQL (for Docker setup)
POSTGRES_USER=postgres
POSTGRES_PASSWORD=secure_postgres_password_123
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_VOLUME=./volumes/postgres

# LangGraph Checkpointer Database
LANGGRAPH_CHECKPOINTER_POSTGRES_DB=langgraph_checkpointer
LANGGRAPH_CHECKPOINTER_POSTGRES_USER=postgres
LANGGRAPH_CHECKPOINTER_POSTGRES_PASSWORD=secure_postgres_password_123
LANGGRAPH_CHECKPOINTER_POSTGRES_HOST=localhost
LANGGRAPH_CHECKPOINTER_POSTGRES_PORT=5432

# LangFuse Database
LANGFUSE_POSTGRES_DB=langfuse
```

### 2. Start PostgreSQL Database

Start the PostgreSQL database using Docker Compose:

```bash
cd backend
docker-compose up postgres -d
```

This will:
- Start a PostgreSQL container
- Create the databases specified in `POSTGRES_MULTIPLE_DATABASES`
- Make the database accessible on `localhost:5432`

### 3. Install Dependencies

Install the project dependencies including test dependencies:

```bash
cd backend
pip install -e .[dev]
```

Or if using uv:

```bash
cd backend
uv sync --dev
```

## Running Tests

To run all tests:

```bash
cd backend
pytest test/
```

To run specific test file:

```bash
cd backend
pytest test/test_user_models.py
```

To run with verbose output:

```bash
cd backend
pytest test/ -v
```

## Test Files

- `conftest.py`: Pytest fixtures for database setup
- `test_user_models.py`: Tests for User model and relationships
- `test_cv_models.py`: Tests for CV-related models
- `test_roadmap_models.py`: Tests for roadmap models

## Database

The tests use the PostgreSQL database configured in `settings.app.postgres.connection_string`.

**Important**: Make sure the database is running before running tests. The tests will:
- Connect to the database using credentials from `.env`
- Create all tables before running tests
- Drop all tables after tests complete

## Fixtures

- `engine`: Creates SQLAlchemy engine using app database settings
- `tables`: Creates all tables before tests and drops them after
- `db_session`: Provides database session for each test

## Troubleshooting

### Database Connection Issues

If you get connection errors:
1. Make sure PostgreSQL is running: `docker-compose ps`
2. Check database logs: `docker-compose logs postgres`
3. Verify `.env` variables are correct
4. Test connection manually: `psql -h localhost -p 5432 -U your_app_db_user -d your_app_db_name`

### Permission Issues

If you get permission errors:
1. Make sure the database user has proper permissions
2. Check that the database was created correctly during Docker startup
3. Try recreating the database: `docker-compose down -v && docker-compose up postgres -d`

### Pytest Collection Errors

If pytest tries to collect tests from unexpected directories (like `volumes/`):
1. The pytest configuration in `pyproject.toml` should prevent this
2. If you still see errors, you can run tests more specifically:
   ```bash
   pytest backend/test/
   ```
3. Or exclude directories explicitly:
   ```bash
   pytest --ignore=volumes/
   ```

### Docker Volume Issues

If you encounter issues with Docker volumes:
1. Clean up volumes: `docker-compose down -v`
2. Remove volumes directory: `rm -rf volumes/`
3. Restart: `docker-compose up postgres -d`