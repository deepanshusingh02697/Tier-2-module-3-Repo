from __future__ import annotations

from datetime import datetime, timezone

from app.exceptions import TaskNotFoundError
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate


class TaskService:
    """In-memory task service providing CRUD operations."""

    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    def list_tasks(self) -> list[Task]:
        """Return all tasks in insertion order."""
        return list(self._tasks.values())

    def get_task(self, task_id: int) -> Task:
        """Return a task by ID or raise TaskNotFoundError."""
        task = self._tasks.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def create_task(self, data: TaskCreate) -> Task:
        """Create and store a new task."""
        now = self._now()
        task = Task(
            id=self._next_id,
            title=data.title,
            description=data.description,
            completed=data.completed,
            created_at=now,
            updated_at=now,
        )
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def update_task(self, task_id: int, data: TaskUpdate) -> Task:
        """Update an existing task with only the fields provided."""
        task = self.get_task(task_id)
        updates = data.model_dump(exclude_unset=True)

        if not updates:
            return task

        for field, value in updates.items():
            setattr(task, field, value)

        task.updated_at = self._now()
        return task

    def delete_task(self, task_id: int) -> None:
        """Delete a task by ID or raise TaskNotFoundError."""
        if task_id not in self._tasks:
            raise TaskNotFoundError(task_id)
        del self._tasks[task_id]

    def clear(self) -> None:
        """Remove all tasks. Useful for tests."""
        self._tasks.clear()
        self._next_id = 1
