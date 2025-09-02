FROM python:3.12-slim

# ENV vars
ENV PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Work in /app so .venv lands in /app/.venv
WORKDIR /app

# Copy the project configuration
COPY pyproject.toml .

# Install dependencies
RUN uv sync --no-dev

# Copy the project
COPY . .

# Run application
CMD sh -c 'uv run uvicorn app.main:app --host 0.0.0.0 --port ${APP_PORT}'
