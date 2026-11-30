# Task Manager API

A REST API for managing tasks, built with FastAPI and Pydantic. Tasks are
stored in memory, behind a small storage interface that can be swapped for
a database later without touching the API layer.

## Folder structure

```
model-2/
├── app/
│   ├── __init__.py
│   ├── main.py          # App factory, wiring, exception handlers
│   ├── models.py        # Domain model: Task, TaskStatus
│   ├── schemas.py       # Pydantic request/response contracts
│   ├── storage.py       # In-memory store + TaskNotFoundError
│   └── routers/
│       ├── __init__.py
│       └── tasks.py     # CRUD endpoints for /tasks
├── tests/
│   ├── conftest.py      # Per-test fresh app + client fixtures
│   ├── test_tasks_api.py# Endpoint tests via TestClient
│   └── test_storage.py  # Unit tests for the store
├── pyproject.toml
└── README.md
```

## Setup

Requires Python 3.9+.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Run

```bash
uvicorn app.main:app --reload
```

The API is served at `http://127.0.0.1:8000`:

- Interactive docs: `http://127.0.0.1:8000/docs`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`

## Run tests

```bash
python -m pytest -v
```

## Endpoints

| Method   | Path            | Description                        | Success | Errors      |
| -------- | --------------- | ---------------------------------- | ------- | ----------- |
| `POST`   | `/tasks`        | Create a task                      | `201`   | `422`      |
| `GET`    | `/tasks`        | List tasks, optional `?status=`    | `200`   | `422`      |
| `GET`    | `/tasks/{id}`   | Get a single task                  | `200`   | `404`, `422` |
| `PUT`    | `/tasks/{id}`   | Update a task (partial allowed)   | `200`   | `404`, `422` |
| `DELETE` | `/tasks/{id}`   | Delete a task                      | `204`   | `404`, `422` |

Task statuses: `todo`, `in_progress`, `done`.

### Validation rules

- `title`: required, 1–100 characters.
- `description`: optional, max 1000 characters.
- `status`: optional enum, defaults to `todo`.
- `PUT` only changes fields present in the request body.

### Error format

All errors return JSON in FastAPI's standard shape:

```json
{"detail": "Task with id 999 not found"}
```

## Example usage

```bash
# Create a task
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write report", "description": "Quarterly report"}'

# List all tasks
curl http://127.0.0.1:8000/tasks

# List only finished tasks
curl "http://127.0.0.1:8000/tasks?status=done"

# Get one task
curl http://127.0.0.1:8000/tasks/1

# Update a task (partial)
curl -X PUT http://127.0.0.1:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "done"}'

# Delete a task
curl -X DELETE http://127.0.0.1:8000/tasks/1
```

## Design notes

- **Layering**: `models` (domain) ← `schemas` / `storage` ← `routers` ←
  `main` (wiring). Each module has one responsibility.
- **Validation**: Pydantic v2 schemas validate every request body and query
  parameter; invalid input becomes `422` automatically.
- **Error handling**: the store raises `TaskNotFoundError`, which a single
  exception handler in `main.py` maps to a `404` JSON response.
- **Testability**: `create_app()` builds a fresh app with an empty store,
  so every test runs in isolation.
- **Swapping storage**: replace `TaskStore` with a database-backed class
  exposing the same `create/get/list/update/delete` interface.
