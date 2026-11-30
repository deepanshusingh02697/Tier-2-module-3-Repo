"""In-memory task storage.

The store exposes a small, stable interface (create, get, list, update,
delete) so it can later be replaced by a database-backed implementation
without touching the API layer.
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional

from .models import Task, TaskStatus


class TaskNotFoundError(LookupError):
    """Raised when a requested task does not exist."""

    def __init__(self, task_id: int) -> None:
        super().__init__("Task with id {} not found".format(task_id))
        self.task_id = task_id


class TaskStore:
    """Thread-unsafe, in-memory implementation of task storage."""

    def __init__(self) -> None:
        self._tasks: Dict[int, Task] = {}
        self._next_id = 1

    def create(
        self,
        title: str,
        description: str = "",
        status: TaskStatus = TaskStatus.TODO,
    ) -> Task:
        """Create and store a new task, returning it."""
        now = datetime.now(timezone.utc)
        task = Task(
            id=self._next_id,
            title=title,
            description=description,
            status=status,
            created_at=now,
            updated_at=now,
        )
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task:
        """Return the task with the given id.

        Raises:
            TaskNotFoundError: If no task with the given id exists.
        """
        try:
            return self._tasks[task_id]
        except KeyError as exc:
            raise TaskNotFoundError(task_id) from exc

    def list(self, status: Optional[TaskStatus] = None) -> List[Task]:
        """Return all tasks, optionally filtered by status, ordered by id."""
        tasks = list(self._tasks.values())
        if status is not None:
            tasks = [task for task in tasks if task.status == status]
        return sorted(tasks, key=lambda task: task.id)

    def update(self, task_id: int, **changes: object) -> Task:
        """Apply the given field changes to a task and refresh updated_at.

        Raises:
            TaskNotFoundError: If no task with the given id exists.
        """
        task = self.get(task_id)
        for field, value in changes.items():
            setattr(task, field, value)
        task.updated_at = datetime.now(timezone.utc)
        return task

    def delete(self, task_id: int) -> None:
        """Remove the task with the given id.

        Raises:
            TaskNotFoundError: If no task with the given id exists.
        """
        if task_id not in self._tasks:
            raise TaskNotFoundError(task_id)
        del self._tasks[task_id]
