# PAT App - Simple Passcode Authentication Trial App

A modern, passwordless authentication system using One-Time Passcodes (OTP) delivered via email. This project demonstrates a secure, low-friction authentication flow built with FastAPI, React, PostgreSQL, and Redis.

## Architecture

- **Frontend**: React 18 + Vite + TypeScript
- **Backend**: Python 3.11 + FastAPI
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Email**: Mailhog (local development)
- **Deployment**: Docker + Docker Compose

## Features

- Passwordless authentication via email OTP
- Secure session management with JWT (HTTP-only cookies)
- Protected routes with authentication middleware
- Local-first development with cloud scalability
- Comprehensive testing (target: ≥80% coverage)
- TDD approach with structured observability

## Project Structure

```
.
├── backend/                 # FastAPI backend service
│   ├── app/
│   │   ├── api/            # API route handlers
│   │   ├── core/           # Configuration and utilities
│   │   ├── models/         # SQLAlchemy database models
│   │   ├── services/       # Business logic services
│   │   └── schemas/        # Pydantic request/response schemas
│   ├── tests/              # Backend tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               # React/Vite frontend
│   ├── src/
│   │   ├── components/     # Reusable React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API client services
│   │   ├── types/          # TypeScript type definitions
│   │   └── hooks/          # Custom React hooks
│   ├── Dockerfile
│   └── package.json
├── docs/                   # Project documentation
│   ├── ai.md              # AI workflow instructions
│   ├── product-spec.md    # Product requirements
│   ├── tech-spec.md       # Technical architecture
│   ├── status.md          # Implementation status
│   └── complete.md        # Completed features
├── docker-compose.yml     # Docker orchestration
├── Makefile              # Development commands
└── .env.example          # Environment variables template

```

## Getting Started

### Prerequisites

- Docker Desktop (or Docker Engine + Docker Compose)
- Git

### Initial Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd playground
   ```

2. **Create environment file**:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` if you need to customize any configuration values.

3. **Build and start services**:
   ```bash
   make dev
   ```

   This will:
   - Build Docker images for frontend and backend
   - Start PostgreSQL, Redis, and Mailhog
   - Start the application in development mode with hot-reload

### Accessing Services

Once running, you can access:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Mailhog UI**: http://localhost:8025 (view emails)
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## Development Commands

The project uses a `Makefile` for common operations:

```bash
make up       # Start all services (detached)
make down     # Stop and remove all services
make dev      # Build and run in development mode
make build    # Build production images
make lint     # Run linters (flake8, mypy, ESLint)
make test     # Run tests with coverage
make clean    # Remove containers, volumes, and temp files
make help     # Display available commands
```

## Development Workflow

### Backend Development

The backend uses FastAPI with auto-reload enabled in development:

```bash
# Backend will automatically reload on code changes
docker-compose logs -f pat-backend

# Run tests
make test

# Run linters
make lint
```

### Frontend Development

The frontend uses Vite with HMR (Hot Module Replacement):

```bash
# Frontend will automatically reload on code changes
docker-compose logs -f pat-frontend

# Access the app at http://localhost:5173
```

### Database Migrations

The project uses Alembic for database migrations:

```bash
# Create a new migration
docker-compose exec pat-backend alembic revision --autogenerate -m "Description"

# Apply migrations
docker-compose exec pat-backend alembic upgrade head

# Rollback migration
docker-compose exec pat-backend alembic downgrade -1
```

## Testing

### Backend Tests

```bash
# Run all tests with coverage
docker-compose exec pat-backend pytest --cov=app --cov-report=term-missing

# Run specific test file
docker-compose exec pat-backend pytest tests/test_auth.py

# Run with coverage report
docker-compose exec pat-backend pytest --cov=app --cov-report=html
```

### Frontend Tests

```bash
# Run tests
docker-compose exec pat-frontend npm test

# Run with coverage
docker-compose exec pat-frontend npm run test:coverage
```

## Email Testing

Mailhog captures all emails sent by the application:

1. Open http://localhost:8025 in your browser
2. Trigger an authentication flow in the app
3. View the OTP email in Mailhog's interface

## Project Documentation

Detailed documentation is available in the `docs/` directory:

- [docs/product-spec.md](docs/product-spec.md) - Product requirements and user stories
- [docs/tech-spec.md](docs/tech-spec.md) - Technical architecture and design decisions
- [docs/ai.md](docs/ai.md) - AI-assisted development workflow
- [docs/status.md](docs/status.md) - Current implementation status
- [docs/complete.md](docs/complete.md) - Completed features

## Environment Variables

Key environment variables (see [.env.example](.env.example) for full list):

| Variable | Description | Default |
|----------|-------------|---------|
| `POSTGRES_USER` | PostgreSQL username | patapp |
| `POSTGRES_PASSWORD` | PostgreSQL password | dev_password_change_in_production |
| `JWT_SECRET_KEY` | Secret key for JWT signing | (must be set) |
| `OTP_EXPIRY_MINUTES` | OTP validity period | 5 |
| `FRONTEND_URL` | Frontend URL for CORS | http://localhost:5173 |

## Contributing

This is a trial/demo project. For development guidelines:

1. Follow TDD principles (write tests first)
2. Maintain ≥80% test coverage
3. Run linters before committing
4. Update documentation when adding features

## License

This project is for demonstration and trial purposes.