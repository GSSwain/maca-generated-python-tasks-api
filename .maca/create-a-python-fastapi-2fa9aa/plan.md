# Implementation Plan: FastAPI Task Management API

This plan outlines the steps to build a production-ready FastAPI REST API for task management using Pydantic v2, SQLAlchemy, SQLite, and Alembic, managed by `uv`.

## Project Structure
```text
.
├── .python-version
├── .gitignore
├── pyproject.toml
├── alembic.ini
├── src/
│   └── app/
│       ├── __init__.py
│       ├── main.py           # FastAPI app entry point
│       ├── database.py       # SQLAlchemy engine and session config
│       ├── models.py         # SQLAlchemy ORM models
│       ├── schemas.py        # Pydantic v2 models
│       ├── crud.py           # Database abstraction layer
│       └── api/
│           ├── __init__.py
│           └── tasks.py      # Task-related endpoints
├── migrations/               # Alembic migration files
└── tests/
    ├── conftest.py          # Pytest fixtures
    └── test_tasks.py        # API tests
```

## Implementation Steps

### Phase 1: Project Initialization & Environment Setup
1.  **Initialize Environment**: Create the core configuration files for the `uv` package manager and Python versioning.
2.  **Dependency Management**: Define runtime and development dependencies in `pyproject.toml`.
3.  **Git Configuration**: Create a standard `.gitignore` for Python and SQLite.

### Phase 2: Database & Persistence Layer
4.  **Database Configuration**: Set up the SQLAlchemy engine, session factory, and `Base` class using SQLite.
5.  **ORM Models**: Define the `Task` model (ID, title, description, completed status, timestamps).
6.  **Migrations Setup**: Initialize Alembic and configure it to point to the SQLAlchemy models and the SQLite database.

### Phase 3: Data Validation & Business Logic
7.  **Pydantic Schemas**: Create request and response schemas (e.g., `TaskCreate`, `TaskUpdate`, `TaskRead`) using Pydantic v2.
8.  **CRUD Operations**: Implement a repository layer to handle database interactions (Create, Read, Update, Delete) for tasks.

### Phase 4: API Development
9.  **Router Implementation**: Create the `tasks.py` router to handle the specific CRUD endpoints.
10. **Health Check**: Implement a simple `GET /health` endpoint in the main app.
11. **Main Application**: Assemble the FastAPI app, include the routers, and configure global exception handling.

### Phase 5: Testing & Quality Assurance
12. **Test Fixtures**: Create a `conftest.py` to provide a test database session and a `TestClient` instance.
13. **Unit/Integration Tests**: Write tests for all CRUD endpoints, ensuring proper status codes and validation errors.

---

## File Manifest

### Root Configuration
- [NEW] `.python-version`: Set to `3.12` or `3.13`.
- [NEW] `.gitignore`: Standard Python/SQLite/Alembic ignores.
- [NEW] `pyproject.toml`: PEP 621 compliant file including `fastapi`, `sqlalchemy`, `alembic`, `pydantic`, `uvicorn`, and `pytest`.
- [NEW] `alembic.ini`: Configuration for the migration tool.

### Application Source (`src/app/`)
- [NEW] `src/app/database.py`: SQLAlchemy `create_engine`, `sessionmaker`, and `declarative_base`.
- [NEW] `src/app/models.py`: SQLAlchemy `Task` model definition.
- [NEW] `src/app/schemas.py`: Pydantic v2 `BaseModel` definitions for Task objects.
- [NEW] `src/app/crud.py`: Functions for `get_task`, `create_task`, `update_task`, and `delete_task`.
- [NEW] `src/app/api/tasks.py`: FastAPI `APIRouter` containing the requested endpoints.
- [NEW] `src/app/main.py`: FastAPI `FastAPI()` instance, router inclusion, and `/health` endpoint.

### Migrations & Tests
- [NEW] `migrations/`: Directory for Alembic generated scripts.
- [NEW] `tests/conftest.py`: Pytest fixtures for `TestClient` and DB session.
- [NEW] `tests/test_tasks.py`: Test cases for all CRUD operations.

## Build & Execution Commands
- **Install Dependencies**: `uv sync`
- **Run Migrations**: `uv run alembic revision --autogenerate -m "Initial migration" && uv run alembic upgrade head`
- **Run Server**: `uv run uvicorn app.main:app --reload`
- **Run Tests**: `uv run pytest`