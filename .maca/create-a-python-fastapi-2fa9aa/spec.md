# Technical Specification: FastAPI Task Management API

This document outlines the technical specifications for a production-ready FastAPI REST API for managing tasks. The system utilizes Pydantic v2 for data validation, SQLAlchemy for ORM, and SQLite for persistence.

## Public Interfaces & Integration Contracts

### Database Layer (`src/app/database.py`)
- `engine`: `sqlalchemy.engine.Engine` (SQLite connection)
- `SessionLocal`: `sqlalchemy.orm.sessionmaker` (Thread-local session factory)
- `Base`: `sqlalchemy.orm.declarative_base.DeclarativeBase` (Base class for ORM models)

### Models (`src/app/models.py`)
- `Task`: SQLAlchemy Model
    - `id`: `int` (Primary Key)
    - `title`: `str` (Required)
    - `description`: `str` (Optional)
    - `completed`: `bool` (Default: `False`)
    - `created_at`: `datetime` (Default: `datetime.utcnow`)

### Schemas (`src/app/schemas.py`)
- `TaskBase`: `pydantic.BaseModel`
    - `title`: `str`
    - `description`: `Optional[str]`
- `TaskCreate`: `TaskBase`
- `TaskUpdate`: `pydantic.BaseModel`
    - `title`: `Optional[str]`
    - `description`: `Optional[str]`
    - `completed`: `Optional[bool]`
- `TaskRead`: `TaskBase` + `id: int`, `completed: bool`, `created_at: datetime`

### CRUD Layer (`src/app/crud.py`)
- `get_task(db: Session, id: int) -> Optional[Task]`: Returns a `Task` model or `None`.
- `get_tasks(db: Session) -> List[Task]`: Returns a list of `Task` models.
- `create_task(db: Session, task_in: TaskCreate) -> Task`: Returns the created `Task` model.
- `update_task(db: Session, id: int, task_in: TaskUpdate) -> Optional[Task]`: Returns updated `Task` or `None`.
- `delete_task(db: Session, id: int) -> bool`: Returns `True` if deleted, `False` otherwise.

### API Endpoints (`src/app/api/tasks.py`)
- `GET /tasks`: `List[TaskRead]`
- `POST /tasks`: `TaskRead` (Status 201)
- `GET /tasks/{id}`: `TaskRead` (Status 200)
- `PUT /tasks/{id}`: `TaskRead` (Status 200)
- `DELETE /tasks/{id}`: `None` (Status 204)
- `GET /health`: `{"status": "ok"}`

## Implementation Tasks

- **T1**: Project Initialization [COMPLEXITY: SIMPLE] [DEPENDS: none] [FILES: .python-version, .gitignore, pyproject.toml]
  Create the `uv` configuration files, including `pyproject.toml` with `fastapi`, `sqlalchemy`, `alembic`, `pydantic`, and `pytest` dependencies.

- **T2**: Database Configuration [COMPLEXITY: SIMPLE] [DEPENDS: T1] [FILES: src/app/database.py]
  Initialize the SQLAlchemy engine, `SessionLocal` factory, and `Base` class using a local SQLite file.

- **T3**: ORM Model Definition [COMPLEXITY: SIMPLE] [DEPENDS: T2] [FILES: src/app/models.py]
  Define the `Task` SQLAlchemy model with appropriate types and constraints.

- **T4**: Pydantic Schemas [COMPLEXITY: SIMPLE] [DEPENDS: T3] [FILES: src/app/schemas.py]
  Define `TaskCreate`, `TaskUpdate`, and `TaskRead` schemas using Pydantic v2, ensuring `from_attributes=True` is set for `TaskRead`.

- **T5**: CRUD Repository [COMPLEXITY: MEDIUM] [DEPENDS: T3, T4] [FILES: src/app/crud.py]
  Implement the logic for database interactions (Create, Read, Update, Delete) using the `Session` object.

- **T6**: Task Router [COMPLEXITY: MEDIUM] [DEPENDS: T5] [FILES: src/app/api/tasks.py]
  Implement the FastAPI `APIRouter` with the requested CRUD endpoints, including proper status codes and error handling.

- **T7**: Main Application [COMPLEXITY: SIMPLE] [DEPENDS: T6] [FILES: src/app/main.py]
  Initialize the `FastAPI` app, include the `tasks` router, and implement the `GET /health` endpoint.

- **T8**: Unit Tests for CRUD [COMPLEXITY: SIMPLE] [DEPENDS: T5] [FILES: tests/test_tasks.py]
  Write unit tests for the `crud.py` functions using a mock or in-memory SQLite database.

- **T9**: Integration Tests [COMPLEXITY: SIMPLE] [DEPENDS: T7, T8] [FILES: tests/conftest.py, tests/test_tasks.py]
  Create `pytest` fixtures for `TestClient` and a scoped database session, then write integration tests for all API endpoints.

- **T10**: Alembic Migration [COMPLEXITY: SIMPLE] [DEPENDS: T3] [FILES: alembic.ini, migrations/]
  Initialize Alembic and generate the initial migration to create the `Task` table.

## Automated Testing Specification
- **Unit Tests**: Verify that `crud.py` correctly interacts with the SQLAlchemy models (e.g., ensuring `update_task` handles partial updates).
- **Integration Tests**: Use `FastAPI.testclient.TestClient` to verify:
    - `POST /tasks` returns 201 and valid JSON.
    - `GET /tasks/{id}` returns 404 for non-existent IDs.
    - `PUT /tasks/{id}` correctly updates fields.
    - `DELETE /tasks/{id}` returns 204.
- **Validation Tests**: Ensure Pydantic v2 correctly rejects requests with missing required fields or incorrect data types (e.g., string in a boolean field).

## Constraints & Requirements
- **Persistence**: Must use SQLite.
- **Validation**: Must use Pydantic v2 `BaseModel`.
- **Dependency Management**: Must use `uv` for environment synchronization.
- **Error Handling**: Use FastAPI's `HTTPException` for 404s and 400s.
- **Concurrency**: Ensure the database session is handled via a `Depends(get_db)` generator to ensure thread safety.