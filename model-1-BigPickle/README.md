# Task Management API

Simple REST API for task management built with FastAPI, Pydantic validation, and pytest tests.

## Folder Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── dependencies.py        # Shared service dependency
│   ├── exceptions.py          # Domain exceptions
│   ├── main.py                # FastAPI app and exception handlers
│   ├── models.py              # Internal task model
│   ├── schemas.py             # Pydantic request/response schemas
│   ├── routes/
│   │   ├── __init__.py
│   │   └── tasks.py           # Task CRUD endpoints
│   └── services/
│       ├── __init__.py
│       └── task_service.py    # In-memory task business logic
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # Pytest fixtures
│   ├── test_task_service.py   # Service unit tests
│   └── test_tasks_api.py      # API tests
├── pytest.ini
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.9+

## Setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the Application

Start the development server:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- API: `http://127.0.0.1:8000`
- Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Run Tests

```bash
pytest
```

For verbose output:

```bash
pytest -v
```

## API Endpoints

| Method | Path | Description | Success Status |
|---|---|---|---|
| `GET` | `/tasks` | List all tasks | `200 OK` |
| `POST` | `/tasks` | Create a task | `201 Created` |
| `GET` | `/tasks/{task_id}` | Get a task by ID | `200 OK` |
| `PUT` | `/tasks/{task_id}` | Update a task | `200 OK` |
| `PATCH` | `/tasks/{task_id}` | Partially update a task | `200 OK` |
| `DELETE` | `/tasks/{task_id}` | Delete a task | `204 No Content` |
| `GET` | `/health` | Health check | `200 OK` |

## Example Requests

Create a task:

```bash
curl -X POST "http://127.0.0.1:8000/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "description": "Milk and eggs", "completed": false}'
```

Update a task:

```bash
curl -X PATCH "http://127.0.0.1:8000/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

## Notes

- Tasks are stored in memory for simplicity. Restarting the server resets data.
- Validation is handled by Pydantic schemas.
- Missing tasks return a `404` response with a descriptive `detail` message.
