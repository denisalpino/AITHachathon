# Frontend

This folder contains React frontend code. It is built using Vite and TypeScript, and it is designed to work with the backend API provided by the Backend folder.

# Technology stack

- **React**: A JavaScript library for building user interfaces.
- **Vite**: A fast build tool that provides a development server and builds the application
- **TypeScript**: A superset of JavaScript that adds static typing.
- **Node.js**: JavaScript runtime for building the application.
- **Docker**: Containerization platform for deploying the application.
- **Docker Compose**: Tool for defining and running multi-container Docker applications.

# Project structure

```plaintext
.
├── docker-compose.yaml # Docker Compose file for orchestrating frontend service
├── dockerfile # Dockerfile for building the frontend service
├── index.html # Main HTML file for the frontend application
├── node_modules # Node.js dependencies
├── package.json # Project metadata and dependencies
├── package-lock.json # Lock file for exact dependency versions
├── README.md # Documentation for the frontend project
├── src # Source code for the frontend application
│   ├── App.jsx # Main application component
│   └── main.jsx # Entry point for the React application
└── vite.config.js # Vite configuration file
```

# Development setup

1. Navigate to the `frontend` directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Copy the `.env.example` file to `.env` and update the environment variables as needed:
```bash
cp .env.example .env
```

4. Start the development server:
```bash
npm run dev
```

5. Open your browser and navigate to `http://localhost:${APP_PORT}` to view the application.

# Deployment setup

1. Copy the `.env.example` file to `.env` and update the environment variables as needed:
```bash
cp .env.example .env
```

2. Run docker compose to build and serve the application:
```bash
docker compose up --build
```
