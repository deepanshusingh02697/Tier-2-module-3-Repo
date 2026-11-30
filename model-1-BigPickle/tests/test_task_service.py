from __future__ import annotations

import pytest

from app.exceptions import TaskNotFoundError
from app.schemas import TaskCreate, TaskUpdate
from app.services.task_service import TaskService


@pytest.fixture()
def service() -> TaskService:
    return TaskService()


def test_create_task(service: TaskService) -> None:
    task = service.create_task(
        TaskCreate(title="Write tests", description="Add unit tests", completed=False)
    )

    assert task.id == 1
    assert task.title == "Write tests"
    assert task.description == "Add unit tests"
    assert task.completed is False
    assert task.created_at == task.updated_at


def test_list_tasks(service: TaskService) -> None:
    service.create_task(TaskCreate(title="Task 1"))
    service.create_task(TaskCreate(title="Task 2"))

    tasks = service.list_tasks()

    assert len(tasks) == 2
    assert [task.title for task in tasks] == ["Task 1", "Task 2"]


def test_get_task(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="Read me"))

    task = service.get_task(created.id)

    assert task.id == created.id
    assert task.title == "Read me"


def test_get_task_not_found(service: TaskService) -> None:
    with pytest.raises(TaskNotFoundError) as exc_info:
        service.get_task(999)

    assert exc_info.value.task_id == 999


def test_update_task(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="Old", description="Desc"))

    updated = service.update_task(
        created.id,
        TaskUpdate(title="New", completed=True),
    )

    assert updated.id == created.id
    assert updated.title == "New"
    assert updated.description == "Desc"
    assert updated.completed is True
    assert updated.updated_at >= updated.created_at


def test_update_task_no_changes(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="Same"))
    original_updated_at = created.updated_at

    updated = service.update_task(created.id, TaskUpdate())

    assert updated.title == "Same"
    assert updated.updated_at == original_updated_at


def test_update_task_not_found(service: TaskService) -> None:
    with pytest.raises(TaskNotFoundError):
        service.update_task(123, TaskUpdate(title="Missing"))


def test_delete_task(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="Delete me"))

    service.delete_task(created.id)

    assert service.list_tasks() == []
    with pytest.raises(TaskNotFoundError):
        service.get_task(created.id)


def test_delete_task_not_found(service: TaskService) -> None:
    with pytest.raises(TaskNotFoundError):
        service.delete_task(42)
