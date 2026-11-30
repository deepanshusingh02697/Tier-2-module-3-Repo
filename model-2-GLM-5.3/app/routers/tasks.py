"""CRUD endpoints for tasks."""

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, Query, Request, status

from .. import schemas
from ..models import Task, TaskStatus
from ..storage import TaskStore

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_store(request: Request) -> TaskStore:
    """Return the task store attached to the application instance."""
    return request.app.state.store


StoreDep = Annotated[TaskStore, Depends(get_store)]


@router.post(
    "",
    response_model=schemas.TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
)
def create_task(payload: schemas.TaskCreate, store: StoreDep) -> Task:
    """Create a new task from the given payload."""
    return store.create(
        title=payload.title,
        description=payload.description,
        status=payload.status,
    )


@router.get("", response_model=List[schemas.TaskRead], summary="List tasks")
def list_tasks(
    store: StoreDep,
    task_status: Optional[TaskStatus] = Query(
        default=None,
        alias="status",
        description="Only return tasks with this status.",
    ),
) -> List[Task]:
    """List all tasks, optionally filtered by status."""
    return store.list(task_status)


@router.get(
    "/{task_id}",
    response_model=schemas.TaskRead,
    summary="Get a task by id",
)
def get_task(task_id: int, store: StoreDep) -> Task:
    """Return a single task.

    Raises:
        TaskNotFoundError: Mapped to a 404 response.
    """
    return store.get(task_id)


@router.put(
    "/{task_id}",
    response_model=schemas.TaskRead,
    summary="Update a task",
)
def update_task(
    task_id: int,
    payload: schemas.TaskUpdate,
    store: StoreDep,
) -> Task:
    """Update a task. Only fields present in the payload are changed.

    Raises:
        TaskNotFoundError: Mapped to a 404 response.
    """
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    return store.update(task_id, **changes)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(task_id: int, store: StoreDep) -> None:
    """Delete a task.

    Raises:
        TaskNotFoundError: Mapped to a 404 response.
    """
    store.delete(task_id)
