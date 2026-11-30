from __future__ import annotations

class TaskNotFoundError(Exception):
    """Raised when a task with the given ID does not exist."""

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Task with id {task_id} not found")
