"""Shared pytest fixtures."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def client() -> TestClient:
    """A test client backed by a fresh app and empty store per test."""
    return TestClient(create_app())


@pytest.fixture()
def sample_task(client: TestClient) -> dict:
    """A pre-created task returned as JSON."""
    response = client.post(
        "/tasks",
        json={"title": "Write report", "description": "Quarterly report"},
    )
    assert response.status_code == 201
    return response.json()
