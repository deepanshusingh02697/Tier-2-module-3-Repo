from __future__ import annotations

from fastapi.testclient import TestClient


def test_create_task(client: TestClient) -> None:
    response = client.post(
        "/tasks",
        json={"title": "Buy milk", "description": "2 liters", "completed": False},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Buy milk"
    assert body["description"] == "2 liters"
    assert body["completed"] is False
    assert "created_at" in body
    assert "updated_at" in body


def test_create_task_validation_error(client: TestClient) -> None:
    response = client.post("/tasks", json={"title": "", "completed": False})

    assert response.status_code == 422


def test_list_tasks(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Task 1"})
    client.post("/tasks", json={"title": "Task 2"})

    response = client.get("/tasks")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert body[0]["title"] == "Task 1"
    assert body[1]["title"] == "Task 2"


def test_get_task(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Read task"}).json()

    response = client.get(f"/tasks/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Read task"


def test_get_task_not_found(client: TestClient) -> None:
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 999 not found"}


def test_update_task(client: TestClient) -> None:
    created = client.post(
        "/tasks", json={"title": "Old title", "description": "Old desc"}
    ).json()

    response = client.patch(
        f"/tasks/{created['id']}",
        json={"title": "New title", "completed": True},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "New title"
    assert body["description"] == "Old desc"
    assert body["completed"] is True


def test_update_task_not_found(client: TestClient) -> None:
    response = client.patch("/tasks/404", json={"title": "Missing"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 404 not found"}


def test_delete_task(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Delete me"}).json()

    response = client.delete(f"/tasks/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(f"/tasks/{created['id']}")
    assert get_response.status_code == 404


def test_delete_task_not_found(client: TestClient) -> None:
    response = client.delete("/tasks/123")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 123 not found"}
