# Architecture Design Document: Simple Passcode Authentication Trial App (PAT App)

## I. Executive Summary

This document outlines the architecture for the **Simple Passcode Authentication Trial App (PAT App)**, designed to test the feasibility and user experience of a low-friction, passwordless login flow based on One-Time Passcodes (OTP) via email.

The proposed architecture strictly adheres to the **Local-First with Cloud Scalability** principle, utilizing a Docker-Compose monorepo for seamless local development parity with a target Kubernetes-based cloud deployment. The system will be composed of two primary microservices: a **FastAPI backend** (for core logic, session, and email handling) and a **React/Vite frontend** (for user interface and session state management).

The design incorporates **12-Factor App principles**, ensuring statelessness, configuration via environment variables, and backing service abstraction. Security is paramount, mandating the use of cryptographically signed JSON Web Tokens (JWT) delivered via secure, HTTP-only cookies for session management. Observability is integrated from the start using OpenTelemetry for distributed tracing and structured logging for maintainability and operational excellence.

| Component | Local Implementation | Cloud Implementation Target | Compliance |
| :--- | :--- | :--- | :--- |
| **Frontend** | React/Vite in Docker | Kubernetes Deployment | 12-Factor (Stateless) |
| **Backend** | FastAPI in Docker | Kubernetes Deployment | Microservices, 12-Factor |
| **Database** | Containerized PostgreSQL | AWS RDS / Google Cloud SQL | Data Architecture, Local-First |
| **Caching/OTP** | Containerized Redis | AWS ElastiCache / Cloud Memorystore | Data Architecture, Portability |
| **Email** | Mailhog Container | AWS SES / SendGrid | Service Abstraction, Local-First |

## II. Architecture Decision Records (ADR)

### ADR-001: OTP Generation, Storage, and Validation
*   **Status:** Decided
*   **Context:** The system requires a time-sensitive, single-use, non-predictable passcode for authentication (US 1.1, 1.2).
*   **Decision:** The FastAPI backend will generate a cryptographically strong, 6-digit numeric OTP using a secure random generator (`secrets` module in Python). This OTP, along with the user ID, creation timestamp, and expiry time (5 minutes, as per PRD assumption), will be temporarily stored in a **Redis cache** instead of the primary PostgreSQL database.
*   **Consequences:**
    1.  **Performance:** Validation checks are highly performant against in-memory Redis, meeting the 500ms API latency NFR.
    2.  **Statelessness:** It maintains the principle that the core process is stateless; the transient OTP data is stored in an abstracted backing service.
    3.  **Cleanup:** Redis keys will be set with a Time-To-Live (TTL) of 5 minutes + buffer, automatically handling the expiry and cleanup of stale tokens.

### ADR-002: Session Management Strategy
*   **Status:** Decided
*   **Context:** Upon successful OTP validation, a session token is required to manage the authenticated state and protect the `/secure` route (US 2.1, NFR Security). The token must be secure and have a short expiry.
*   **Decision:** We will implement **Stateless Session Management** using JSON Web Tokens (JWT). The JWT will contain the User ID and a short expiry claim (e.g., 60 minutes). This token will be delivered to the client via an **HTTP-Only, Secure, SameSite=Strict Cookie**.
*   **Consequences:**
    1.  **Security:** HTTP-Only cookies mitigate Cross-Site Scripting (XSS) attacks by preventing client-side JavaScript access to the token (P0-Critical NFR). Secure and SameSite attributes mitigate Cross-Site Request Forgery (CSRF) and ensure transmission over TLS/HTTPS (P0-Critical NFR).
    2.  **Statelessness:** The backend does not require a database lookup for session validation, only cryptographic verification of the JWT signature, adhering to the 12-Factor App principles.

### ADR-003: Email Service Local Simulation (Mailhog)
*   **Status:** Decided
*   **Context:** The authentication flow is critically dependent on email delivery, but a cloud email service (SES/SendGrid) is unsuitable and costly for local development (US 1.1).
*   **Decision:** The local development environment will use a containerized **Mailhog** instance. The FastAPI configuration will use a service abstraction layer to switch the SMTP settings to point to Mailhog's local port (e.g., `smtp://mailhog:1025`) in the `development` environment.
*   **Consequences:**
    1.  **Local-First:** Developers can immediately view and inspect sent emails via Mailhog's web UI without requiring external cloud credentials or quotas.
    2.  **Portability:** The mailer code will use a service interface (Service Abstraction Layer), allowing the `production` configuration to seamlessly switch to AWS SES or SendGrid.

## III. System Architecture & Design

### A. Component Breakdown (Microservices)

| Microservice/Component | Core Business Capability | Technology |
| :--- | :--- | :--- |
| **`pat-frontend`** | User Interface, Session Persistence/Redirect, API Consumption | React/Vite/TypeScript |
| **`pat-backend`** | Authentication Logic, OTP Generation/Validation, User Persistence, Email Dispatch | Python/FastAPI/Uvicorn |
| **`pat-db`** | Primary Datastore (User Emails, Hashed Passcodes if applicable) | PostgreSQL 15 |
| **`pat-redis`** | Caching, Transient OTP Storage, Rate Limiting | Redis 7 |
| **`pat-mailhog`** | Local Email Mocking/Catch-all | Mailhog |

### B. Inter-Service Communication

*   **Synchronous:**
    *   **`pat-frontend` $\leftrightarrow$ `pat-backend`:** All primary communication will be via **RESTful APIs** over HTTPS (TLS).
    *   *Future State (Service Mesh):* In a Kubernetes environment, a **Service Mesh (e.g., Istio/Linkerd)** will be introduced for L7 traffic routing, automated mTLS between services, load balancing, and integrated distributed tracing, improving observability and security without modifying application code.

*   **Asynchronous:**
    *   **`pat-backend` $\rightarrow$ Email Service:** Asynchronous dispatch of the OTP email will be handled by a dedicated task runner (e.g., Celery/Redis Queue) within the backend to ensure the API call latency NFR is met (US 1.1, AC 1).
    *   *Future State (EDA):* For scalability, asynchronous events (e.g., `UserAuthenticatedEvent`, `PasscodeRequestedEvent`) could be published to a message broker (Kafka/SQS) for external consumers (e.g., logging, analytics).

### C. Technology Stack

| Stack Area | Technology | Justification |
| :--- | :--- | :--- |
| **Backend** | Python 3.11, FastAPI, Pydantic, SQLAlchemy 2.0 | FastAPI offers high performance and asynchronous capabilities, suitable for the concurrency NFR (50 req/sec). Python's ecosystem is mature for data handling and scripting. |
| **Frontend** | React, Vite, TypeScript | Modern, high-performance tooling (Vite) and strong type safety (TypeScript) for robust, maintainable UI development (NFR Maintainability). Containerized using a multi-stage Docker build. |
| **Database** | PostgreSQL, Alembic (Migrations) | Robust, feature-rich RDBMS. PostgreSQL is standard for cloud-native applications, supporting managed services (RDS). Alembic ensures portable, version-controlled schema management (Data Architecture). |
| **Testing** | Pytest, Pytest-cov, Jest/React Testing Library | Pytest is the Python standard. Required for achieving the **$\ge 80\%$ test coverage** mandate. |
| **Deployment** | Docker, Docker Compose, Kubernetes (Target) | Ensures **Local-First** parity and a clean path to cloud deployment (EKS/GKE). |

## IV. Data & API Architecture

### A. Data Storage Tiers

| Tier | Purpose | Local Implementation | Cloud Implementation Target |
| :--- | :--- | :--- | :--- |
| **Primary/Relational** | User records (Email, ID, Status) | Containerized PostgreSQL | AWS RDS (Postgres) / Cloud SQL |
| **Caching/Transient** | OTP, Rate Limiting, Session Blacklists (Future) | Containerized Redis | AWS ElastiCache (Redis) / Memorystore |
| **Logging** | Structured Application Logs | Console/Stdout $\rightarrow$ Docker Logs $\rightarrow$ Local Loki | AWS CloudWatch Logs / Loki |

### B. Database & Caching Strategy

1.  **Database (PostgreSQL):**
    *   **ORM:** SQLAlchemy 2.0 will be used to define the data model and execute queries. This ensures **Portable SQL** and abstracts away dialect differences.
    *   **Migrations:** **Alembic** will manage all schema changes. Direct, unmanaged SQL changes (e.g., stored procedures) are prohibited to ensure portability.
    *   **Schema (Core Table):**
        ```sql
        CREATE TABLE users (
            id UUID PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL, -- Stored normalized (lowercase)
            created_at TIMESTAMP NOT NULL DEFAULT NOW()
        );
        ```

2.  **Caching (Redis):**
    *   A simple, custom Python **`CacheService`** class will abstract the Redis connection details and core commands (`SET`, `GET`, `EXPIRE`).
    *   Local: Connects via `pat-redis` container hostname.
    *   Cloud: Connects via managed service endpoint (ElastiCache/Memorystore).
    *   OTP storage keys will follow a defined convention: `otp:user_id:XXXXXX`.

### C. API Specification (OpenAPI Draft)

The following draft illustrates the critical endpoint for initiating the authentication flow (US 1.1).

```yaml
openapi: 3.0.0
info:
  title: PAT App Authentication API
  version: v1
paths:
  /auth/passcode:
    post:
      summary: Initiates the passcode login/registration flow.
      tags:
        - Authentication
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                email:
                  type: string
                  format: email
                  description: The user's email address.
              required:
                - email
      responses:
        '200':
          description: Passcode request successfully initiated. Confirmation message displayed to user.
          content:
            application/json:
              schema:
                type: object
                properties:
                  message:
                    type: string
                    example: "Passcode sent to your email."
        '400':
          description: Invalid email format.
          
  /auth/login:
    post:
      summary: Validates the received passcode and creates a secure session.
      tags:
        - Authentication
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                email:
                  type: string
                  format: email
                passcode:
                  type: string
                  pattern: '^\d{6}$'
              required:
                - email
                - passcode
      responses:
        '200':
          description: Authentication successful. Session token set in HTTP-only cookie.
          headers:
            Set-Cookie:
              schema:
                type: string
                example: "session_jwt=...; HttpOnly; Secure; SameSite=Strict; Path=/"
        '401':
          description: Invalid or Expired Passcode (AC 2, AC 3).
```

## V. Security Architecture

### A. Authentication & Authorization

*   **Authentication (Initial):** Passwordless, OTP-via-Email mechanism.
*   **Authorization (Session):**
    *   **Mechanism:** JWT delivered via an **HTTP-Only, Secure Cookie** (ADR-002).
    *   **Flow:** The client sends the cookie with every request to the backend. The FastAPI middleware intercepts the request, validates the JWT's signature and expiration, extracts the User ID, and grants access to protected routes (US 2.1).
    *   **RBAC/Future:** JWT payload will reserve space for future Role-Based Access Control (RBAC) claims (e.g., `roles: [ "user", "admin" ]`).

### B. Data Protection

*   **Encryption In-Transit (P0-Critical):** All communication (FE $\leftrightarrow$ BE) will be enforced via **TLS/HTTPS**. Locally, Docker Compose will simulate this (e.g., using a reverse proxy with self-signed certs). In production, this is handled by the Load Balancer/Service Mesh.
*   **Encryption At-Rest:**
    *   **Database:** Production PostgreSQL (RDS/Cloud SQL) will utilize the platform's transparent at-rest encryption (AES-256).
    *   **Secrets:** OTPs are transient and stored in memory (Redis/ElastiCache), minimizing the risk profile.
*   **Secret Management:**
    *   **Production:** Secrets (e.g., Database credentials, JWT signing key, Email Service API keys) will be fetched at container startup via a dedicated **Cloud Secret Manager (e.g., AWS Secrets Manager, HashiCorp Vault)**.
    *   **Local:** Non-committed files (`.env.local` or environment variables within the `docker-compose.yml`) will hold the corresponding local secrets.

## VI. Local-First Implementation Strategy

### A. Local Stack Mapping

| Production Component (Cloud Target) | Local Component (Docker Compose) | Abstraction Layer/Principle |
| :--- | :--- | :--- |
| Kubernetes/EKS/GKE | Docker Compose / Local Docker Network | Container Orchestration |
| AWS RDS (PostgreSQL) | `postgres:15-alpine` container | SQLAlchemy/Alembic ORM |
| AWS ElastiCache (Redis) | `redis:7-alpine` container | Custom `CacheService` Abstraction |
| AWS SES / SendGrid | `mailhog/mailhog` container | Custom `EmailService` Abstraction (ADR-003) |
| Cloud Secret Manager | Centralized `.env` file | Configuration Management |

### B. Configuration Strategy

The configuration will strictly follow the priority order: **Defaults $\rightarrow$ Config Files $\rightarrow$ Env Vars $\rightarrow$ Runtime** (12-Factor App).

1.  **Defaults (Code):** Configuration modules in FastAPI will define the baseline settings.
2.  **Config Files:** Not strictly used for application settings, favoring environment variables.
3.  **Env Vars (Centralized .env):** A single `.env` file, consumed by Docker Compose, defines all variables for the local stack (e.g., `POSTGRES_USER`, `JWT_SECRET_KEY`, `EMAIL_HOST=mailhog`).
4.  **Runtime:** In production, Kubernetes secrets/ConfigMaps inject these as environment variables into the running container.

**Example Configuration Overlay (FastAPI Backend):**

| Variable | Default (Code) | Local (`.env`) | Production (K8s Env Var) |
| :--- | :--- | :--- | :--- |
| `DB_HOST` | `localhost` | `pat-db` (Docker Service Name) | Managed RDS Endpoint |
| `EMAIL_HOST` | `smtp.cloud.com` | `pat-mailhog` (Docker Service Name) | `smtp.ses.us-east-1.amazonaws.com` |
| `JWT_SECRET_KEY` | `DEBUG_KEY_DO_NOT_USE` | `${SECURE_LOCAL_KEY}` | `${SECRET_MANAGER_VALUE}` |

## VII. Observability Plan

### A. Key Metrics & SLOs

| Metric/SLO | Target | Tooling | PRD Alignment |
| :--- | :--- | :--- | :--- |
| **SLO (System Uptime)** | 99.9% Uptime (Excluding Planned Maintenance) | Prometheus/Grafana Alerting | Reliability |
| **KPI (Successful Login Rate - SLR)** | $> 90\%$ | Application Metrics (Counter) | Success Metric |
| **API Latency (P95)** | $< 500 \text{ms}$ (Authentication Endpoints) | OpenTelemetry Tracing / Prometheus Histogram | NFR Performance |
| **Error Rate (5xx)** | $< 0.1\%$ | Prometheus Counter/Structured Logs | Reliability |

### B. Monitoring Components

1.  **Structured Logging:**
    *   All services will output logs in **JSON format** to `stdout` and `stderr` (12-Factor App Principle: Logs as Event Streams).
    *   Logs will include key transaction IDs and fields (e.g., `trace_id`, `user_id`, `endpoint`, `level`), allowing correlation with traces and metrics.
    *   *Tooling:* Python's `structlog`, React's logging utilities.

2.  **Metrics:**
    *   **Application Metrics:** Counters for request total, successful/failed OTP attempts (SLR), and API response histograms. Exposed on a `/metrics` endpoint.
    *   **Infrastructure Metrics:** Container resource usage (CPU, Memory, Network I/O).
    *   *Tooling:* **Prometheus** for collection and storage, **Grafana** for visualization and alerting.

3.  **Tracing:**
    *   All requests (FE to BE, BE to DB/Redis/Email) will be instrumented using the **OpenTelemetry** standard.
    *   The FE will generate the initial trace ID, which will be passed via headers (`traceparent`) to the BE, ensuring distributed tracing across the entire transaction path.
    *   *Tooling:* **Jaeger/Tempo** for trace visualization.

## VIII. CI/CD & Deployment Strategy

### A. CI/CD Pipeline Flow

1.  **Commit & Build:** Developer pushes code. CI triggers.
2.  **Linting & Quality:** Runs `mypy`, `flake8` (Python), and ESLint (React/TS).
3.  **Testing (Mandatory $\ge 80\%$ Coverage):**
    *   Runs unit tests (`pytest`, `jest`).
    *   Coverage reports generated using `pytest-cov`. Pipeline fails if coverage is below 80%.
4.  **Containerization:** Multi-stage Docker builds for `pat-frontend` and `pat-backend`.
5.  **Artifact Publishing:** Docker images are tagged and pushed to the container registry (e.g., ECR/GCR).

### B. Deployment Pattern & IaC

*   **Deployment Pattern:** **Canary Deployment** is the recommended pattern to safely roll out changes to a subset of users before a full rollout. This is managed via the Kubernetes ingress controller and **Flagger**.
*   **Infrastructure as Code (IaC):**
    *   **Cloud IaC:** **Terraform/Pulumi** is used exclusively for provisioning the cloud infrastructure (VPC, EKS/GKE cluster, RDS, ElastiCache, Secrets Manager). This provides a clear separation of concerns from application manifests.
    *   **Kubernetes Manifests:** **Kustomize** will manage environment-specific overlays (e.g., different resource requests, environment variables) for the core Kubernetes deployment manifests.

## IX. Local Development Tools (`Makefile` Draft)

To meet the requirement for a root `Makefile` with defined targets, the following structure will be implemented at the root of the monorepo, orchestrating actions across both the React and FastAPI containers.

```makefile
# Root Makefile for PAT App Monorepo
COMPOSE_FILE = docker-compose.yml
DOCKER_COMPOSE = docker-compose -f $(COMPOSE_FILE)

.PHONY: build lint test dev up down

# ==================================
# Development & Orchestration Targets
# ==================================

up: ## Start all services in detached mode
	@echo "Starting PAT App services..."
	$(DOCKER_COMPOSE) up -d

down: ## Stop and remove all running services
	@echo "Stopping PAT App services..."
	$(DOCKER_COMPOSE) down --remove-orphans -v

dev: ## Build and run services (default watch/hot-reload mode)
	@echo "Building and running PAT App in dev mode..."
	$(DOCKER_COMPOSE) build
	$(DOCKER_COMPOSE) up --build

# ==================================
# Quality & Coverage Targets
# ==================================

build: ## Build final production-ready docker images (without running)
	@echo "Building production-ready images..."
	$(DOCKER_COMPOSE) build

lint: ## Run linters for both Frontend and Backend
	@echo "Running backend and frontend linters..."
	# Run FastAPI lint
	$(DOCKER_COMPOSE) exec pat-backend /bin/sh -c "flake8 . && mypy ."
	# Run React lint (assumes a 'lint' script in package.json)
	$(DOCKER_COMPOSE) exec pat-frontend /bin/sh -c "npm run lint"

test: ## Run tests and calculate coverage (Target >= 80%)
	@echo "Running tests and checking coverage..."
	# Run FastAPI tests with coverage
	$(DOCKER_COMPOSE) exec pat-backend /bin/sh -c "pytest --cov=app --cov-report term-missing --cov-fail-under=80"
	# Run React tests
	$(DOCKER_COMPOSE) exec pat-frontend /bin/sh -c "npm test -- --coverage"

```