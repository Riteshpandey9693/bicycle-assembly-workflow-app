# Bicycle Assembly Workflow App

A full-stack application for managing bicycle assembly workflows. Users authenticate with JWT, create bicycles with auto-generated parts, and track each part through Procurement → Assembly → Done stages until the bicycle is complete.

![ER Diagram](docs/ERD.png)

---

## Overview

This project demonstrates production-style development: requirements analysis, ER design, API contract, layered backend architecture, database migrations, JWT authentication, React frontend, integration testing, Swagger documentation, and Docker deployment.

**Default login:** `admin@example.com` / `password123`

---

## Features

- JWT-based authentication with protected routes
- Create bicycles with automatic Body, Wheel, and Handle parts
- Update part quantities and progress workflow stages
- Derived bicycle status (In Progress / Done)
- User-scoped data isolation (ownership checks)
- Interactive Swagger UI at `/docs`
- React dashboard with toast notifications and loading states
- Postman collection for API testing
- Docker Compose for one-command startup

---

## Architecture

```text
┌─────────────┐     HTTP/JSON      ┌─────────────┐     SQLAlchemy    ┌────────────┐
│  React SPA  │ ◄──────────────► │  FastAPI    │ ◄──────────────► │ PostgreSQL │
│  (Vite)     │     JWT Bearer   │  Backend    │                  │            │
└─────────────┘                  └─────────────┘                  └────────────┘
                                       │
                              ┌────────┴────────┐
                              │  Service Layer  │
                              │  Auth / Bicycle │
                              │  / Part         │
                              └─────────────────┘
```

**Backend layers:** Routes → Services → Models → Database

**Frontend layers:** Pages → Components → Services → API Client

---

## Tech Stack

| Layer | Technologies |
|-------|--------------|
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic, Pydantic, python-jose, bcrypt |
| Frontend | React 19, Vite 8, Tailwind CSS v4, Axios, React Router 7 |
| Database | PostgreSQL 16 (SQLite for automated tests) |
| Tooling | pytest, Postman, Docker Compose |

---

## Database Design

| Entity | Key Fields | Relationships |
|--------|------------|---------------|
| User | id, email, hashed_password | One-to-many → Bicycle |
| Bicycle | id, name, user_id, created_at | Many-to-one → User; One-to-many → Part |
| Part | id, name, quantity, stage, bicycle_id | Many-to-one → Bicycle |

Bicycle `status` is derived at read time from part stages.

See [docs/ERD.png](docs/ERD.png) and [docs/API-Contract.md](docs/API-Contract.md).

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | Authenticate and receive JWT |
| GET | `/auth/me` | Get current user profile |
| POST | `/bicycles` | Create bicycle with default parts |
| GET | `/bicycles` | List user's bicycles |
| GET | `/bicycles/{id}` | Get bicycle with parts |
| PUT | `/parts/{id}/quantity` | Update part quantity |
| PUT | `/parts/{id}/next-stage` | Progress part workflow |

Full contract: [docs/API-Contract.md](docs/API-Contract.md)

Swagger UI: `http://localhost:8000/docs`

---

## Project Structure

```text
bicycle-workflow-app/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── auth/            # JWT, hashing, dependencies
│   │   ├── core/            # Config, logging, exceptions
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── routes/          # API route handlers
│   │   ├── schemas/         # Pydantic request/response models
│   │   └── services/        # Business logic
│   ├── alembic/             # Database migrations
│   ├── tests/               # pytest test suite
│   └── main.py              # Application entry point
├── frontend/                # React SPA
│   └── src/
│       ├── api/             # Axios client + interceptors
│       ├── components/      # Reusable UI components
│       ├── context/         # Auth context
│       ├── pages/           # Route pages
│       └── services/        # API service modules
├── docs/                    # Documentation & screenshots
├── postman/                 # Postman collection
├── docker-compose.yml       # Multi-service deployment
└── README.md
```

---

## Installation

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (or use Docker)

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
cp .env.example .env           # Edit values as needed
```

### Database Migrations

```bash
cd backend
alembic upgrade head
```

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env             # Optional: customize API URL
```

---

## Running the Application

### Option 1: Local Development

**Backend** (from `backend/`):

```bash
uvicorn main:app --reload --port 8000
```

**Frontend** (from `frontend/`):

```bash
npm run dev
```

Open `http://localhost:5173` and log in with the default credentials.

### Option 2: Docker Compose

```bash
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |

> After first Docker start, run migrations inside the backend container:
> `docker-compose exec backend alembic upgrade head`

---

## Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

Tests use SQLite automatically — no PostgreSQL required for the test suite.

---

## Screenshots

| Screen | Preview |
|--------|---------|
| Login | ![Login](docs/screenshots/login.png) |
| Bicycle List | ![Bicycle List](docs/screenshots/bicycle-list.png) |
| Create Bicycle | ![Create Bicycle](docs/screenshots/create-bicycle.png) |
| Bicycle Details | ![Bicycle Details](docs/screenshots/bicycle-details.png) |
| Workflow Progress | ![Workflow](docs/screenshots/workflow-progress.png) |
| Swagger | ![Swagger](docs/screenshots/swagger.png) |

---

## Postman Collection

Import `postman/BicycleWorkflow.postman_collection.json` into Postman.

The Login request automatically saves the JWT to the `accessToken` collection variable for subsequent requests.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/bicycle_workflow_db` |
| `SECRET_KEY` | JWT signing key | Change in production |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry | `60` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173` |

### Frontend (`frontend/.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API URL | `http://localhost:8000` |

---

## Future Improvements

- Role-based access control (admin, assembler)
- Real-time updates via WebSockets
- Audit trail for workflow changes
- CI/CD with GitHub Actions
- Frontend E2E tests (Playwright)
- Production nginx reverse proxy config

---

## Interview Preparation

See [docs/interview-prep.md](docs/interview-prep.md) for common technical questions and answers about this project.

---

## License

Educational / assignment project.
