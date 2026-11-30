from __future__ import annotations

from app.services.task_service import TaskService

_task_service = TaskService()


def get_task_service() -> TaskService:
    """Return the shared task service instance."""
    return _task_service
