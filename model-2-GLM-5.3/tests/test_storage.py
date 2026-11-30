"""Unit tests for the in-memory task store."""

import pytest

from app.models import TaskStatus
from app.storage import TaskNotFoundError, TaskStore


def test_create_assigns_sequential_ids():
    store = TaskStore()

    first = store.create("First")
    second = store.create("Second")

    assert first.id == 1
    assert second.id == 2


def test_create_stores_all_fields():
    store = TaskStore()

    task = store.create(
        title="Task",
        description="Details",
        status=TaskStatus.DONE,
    )

    assert task.title == "Task"
    assert task.description == "Details"
    assert task.status == TaskStatus.DONE
    assert task.created_at == task.updated_at


def test_get_returns_stored_task():
    store = TaskStore()
    created = store.create("Task")

    assert store.get(created.id) is created


def test_get_raises_for_missing_id():
    store = TaskStore()

    with pytest.raises(TaskNotFoundError):
        store.get(42)


def test_list_filters_by_status():
    store = TaskStore()
    store.create("Pending")
    store.create("Finished", status=TaskStatus.DONE)

    assert len(store.list()) == 2
    done_tasks = store.list(status=TaskStatus.DONE)

    assert len(done_tasks) == 1
    assert done_tasks[0].title == "Finished"


def test_update_applies_only_given_fields():
    store = TaskStore()
    task = store.create("Original", description="Keep me")

    updated = store.update(task.id, title="Renamed")

    assert updated.title == "Renamed"
    assert updated.description == "Keep me"


def test_update_refreshes_updated_at():
    store = TaskStore()
    task = store.create("Original")

    updated = store.update(task.id, title="Renamed")

    assert updated.updated_at >= task.created_at


def test_update_raises_for_missing_id():
    store = TaskStore()

    with pytest.raises(TaskNotFoundError):
        store.update(42, title="Ghost")


def test_delete_removes_task():
    store = TaskStore()
    task = store.create("Task")

    store.delete(task.id)

    with pytest.raises(TaskNotFoundError):
        store.get(task.id)


def test_delete_raises_for_missing_id():
    store = TaskStore()

    with pytest.raises(TaskNotFoundError):
        store.delete(42)
