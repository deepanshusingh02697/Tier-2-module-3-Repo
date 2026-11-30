"""Pydantic schemas that define the API request and response contracts."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .models import TaskStatus


class TaskCreate(BaseModel):
    """Payload for creating a new task."""

    title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Short summary of the task.",
        examples=["Write API docs"],
    )
    description: str = Field(
        default="",
        max_length=1000,
        description="Optional details about the task.",
    )
    status: TaskStatus = Field(
        default=TaskStatus.TODO,
        description="Initial lifecycle state of the task.",
    )


class TaskUpdate(BaseModel):
    """Payload for updating a task.

    All fields are optional; only fields present in the request are changed.
    """

    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[TaskStatus] = None


class TaskRead(BaseModel):
    """Task representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
