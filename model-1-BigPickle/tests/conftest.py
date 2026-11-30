from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_task_service
from app.main import app


@pytest.fixture(autouse=True)
def reset_task_service() -> None:
    """Ensure each test starts with a clean in-memory store."""
    service = get_task_service()
    service.clear()
    yield
    service.clear()


@pytest.fixture()
def client() -> TestClient:
    """Provide a FastAPI test client."""
    return TestClient(app)
