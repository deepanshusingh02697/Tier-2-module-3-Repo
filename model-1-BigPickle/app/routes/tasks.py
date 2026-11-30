from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status

from app.dependencies import get_task_service
from app.schemas import ErrorResponse, TaskCreate, TaskResponse, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get(
    "",
    response_model=list[TaskResponse],
    summary="List all tasks",
)
def list_tasks(service: TaskService = Depends(get_task_service)) -> list[TaskResponse]:
    return service.list_tasks()


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
)
def create_task(
    payload: TaskCreate, service: TaskService = Depends(get_task_service)
) -> TaskResponse:
    return service.create_task(payload)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Get a task by ID",
)
def get_task(
    task_id: int, service: TaskService = Depends(get_task_service)
) -> TaskResponse:
    return service.get_task(task_id)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Replace/update a task",
)
@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Partially update a task",
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    return service.update_task(task_id, payload)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse}},
    summary="Delete a task",
)
def delete_task(
    task_id: int, service: TaskService = Depends(get_task_service)
) -> Response:
    service.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
