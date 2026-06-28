# Interview Preparation — Bicycle Assembly Workflow

Quick reference for common technical interview questions about this project.

---

## Why FastAPI?

FastAPI provides excellent performance, automatic OpenAPI/Swagger documentation, Pydantic-based type safety, and rapid development. Its dependency injection system keeps routes thin and testable.

---

## Why PostgreSQL?

The domain has clear relational structure: users own bicycles, bicycles have many parts. PostgreSQL enforces referential integrity, supports migrations with Alembic, and scales well for production workloads.

---

## Why a Service Layer?

Business logic lives in `app/services/` instead of route handlers. This separates HTTP concerns from domain rules, improves maintainability, and makes unit testing straightforward without spinning up the full API.

---

## How Does Bicycle Status Work?

Status is **derived**, not stored independently on every update:

- If **all** parts have stage `Done` → bicycle status is `Done`
- Otherwise → `In Progress`

Implemented in `calculate_bicycle_status()` in the bicycle service.

---

## Why JWT?

JWT enables **stateless authentication**. The server validates the token signature and expiry without session storage, which scales well for APIs and simplifies deployment across multiple instances.

---

## How Does the Part Workflow Work?

Each bicycle has three parts: Body, Wheel, Handle.

Stages progress in order:

```text
Procurement → Assembly → Done
```

The `PUT /parts/{id}/next-stage` endpoint advances one stage. Quantity is updated separately via `PUT /parts/{id}/quantity`.

---

## How Is Authorization Enforced?

1. JWT is validated in `get_current_user` dependency
2. Services check `user_id` against bicycle ownership before any mutation
3. Cross-user access raises `403 Access denied`

---

## Frontend Architecture

- **React 19** with Vite for fast dev builds
- **React Router** for protected routes (`ProtectedRoute`, `GuestRoute`)
- **Axios** with interceptors for JWT attach and 401 redirect
- **AuthContext** for global auth state
- **Tailwind CSS v4** for styling

---

## Testing Strategy

| Layer | Approach |
|-------|----------|
| Unit | Service-layer tests with SQLite |
| Integration | Full API flow via `TestClient` |
| Manual | Postman collection + frontend checklist |

47 automated backend tests cover auth, bicycles, parts, and end-to-end flows.

---

## Deployment Options

1. **Local**: PostgreSQL + uvicorn + Vite dev server
2. **Docker**: `docker-compose up --build` runs db, backend, frontend
3. **Production**: Build frontend (`npm run build`), serve static files, run backend with gunicorn/uvicorn workers

---

## Future Improvements

- Role-based access (admin vs assembler)
- Real-time workflow updates via WebSockets
- Audit log for stage transitions
- Email notifications on bicycle completion
- CI/CD pipeline with GitHub Actions
- Frontend E2E tests with Playwright
