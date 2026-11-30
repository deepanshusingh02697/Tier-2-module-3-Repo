from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskBase(BaseModel):
    """Shared fields for task schemas."""

    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: str | None = Field(
        default=None, max_length=1000, description="Optional task description"
    )
    completed: bool = Field(default=False, description="Completion status")


class TaskCreate(TaskBase):
    """Schema for creating a new task."""


class TaskUpdate(BaseModel):
    """Schema for updating an existing task. All fields are optional."""

    title: str | None = Field(
        default=None, min_length=1, max_length=200, description="Task title"
    )
    description: str | None = Field(
        default=None, max_length=1000, description="Optional task description"
    )
    completed: bool | None = Field(default=None, description="Completion status")


class TaskResponse(TaskBase):
    """Schema returned by task endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ErrorResponse(BaseModel):
    """Standard error response schema."""

    detail: str
