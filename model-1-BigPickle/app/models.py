from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Task:
    """Internal task representation used by the service layer."""

    id: int
    title: str
    description: str | None
    completed: bool
    created_at: datetime
    updated_at: datetime
