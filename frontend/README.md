# Frontend

This folder contains ...

# Technology stack

...

# Project structure

```plaintext
.
├── docker-compose.yaml # Docker Compose file for orchestrating frontend service
├── dockerfile # Dockerfile for building the frontend service
├── README.md # Documentation for the frontend project
...
```

# Development setup

1. Navigate to the `frontend` directory:
```bash
cd frontend
```

...

# Deployment setup

1. Copy the `.env.example` file to `.env` and update the environment variables as needed:
```bash
cp .env.example .env
```

2. Run docker compose to build and serve the application:
```bash
docker compose up --build
```
