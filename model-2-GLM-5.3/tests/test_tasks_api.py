"""API-level tests for the task endpoints."""


def test_create_task_returns_201_and_body(client):
    response = client.post(
        "/tasks",
        json={"title": "Write report", "description": "Quarterly report"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Write report"
    assert body["description"] == "Quarterly report"
    assert body["status"] == "todo"
    assert body["created_at"] == body["updated_at"]


def test_create_task_applies_defaults(client):
    response = client.post("/tasks", json={"title": "Only a title"})
    body = response.json()

    assert response.status_code == 201
    assert body["description"] == ""
    assert body["status"] == "todo"


def test_create_task_rejects_empty_title(client):
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422


def test_create_task_rejects_missing_title(client):
    response = client.post("/tasks", json={"description": "no title"})
    assert response.status_code == 422


def test_create_task_rejects_unknown_status(client):
    response = client.post(
        "/tasks", json={"title": "Broken", "status": "archived"}
    )
    assert response.status_code == 422


def test_list_tasks_returns_all_created_tasks(client):
    client.post("/tasks", json={"title": "First"})
    client.post("/tasks", json={"title": "Second"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["First", "Second"]


def test_list_tasks_filters_by_status(client):
    client.post("/tasks", json={"title": "Pending"})
    client.post("/tasks", json={"title": "Finished", "status": "done"})

    response = client.get("/tasks", params={"status": "done"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["title"] == "Finished"


def test_list_tasks_rejects_unknown_status_filter(client):
    response = client.get("/tasks", params={"status": "bogus"})
    assert response.status_code == 422


def test_get_task_returns_created_task(client, sample_task):
    response = client.get("/tasks/{}".format(sample_task["id"]))

    assert response.status_code == 200
    assert response.json() == sample_task


def test_get_missing_task_returns_404(client):
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_task_changes_only_sent_fields(client, sample_task):
    response = client.put(
        "/tasks/{}".format(sample_task["id"]), json={"title": "Renamed"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Renamed"
    assert body["description"] == sample_task["description"]
    assert body["status"] == sample_task["status"]


def test_update_task_accepts_status_change(client, sample_task):
    response = client.put(
        "/tasks/{}".format(sample_task["id"]), json={"status": "in_progress"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


def test_update_task_rejects_empty_title(client, sample_task):
    response = client.put(
        "/tasks/{}".format(sample_task["id"]), json={"title": ""}
    )
    assert response.status_code == 422


def test_update_missing_task_returns_404(client):
    response = client.put("/tasks/999", json={"title": "Nope"})
    assert response.status_code == 404


def test_delete_task_removes_it(client, sample_task):
    task_id = sample_task["id"]

    delete_response = client.delete("/tasks/{}".format(task_id))
    get_response = client.get("/tasks/{}".format(task_id))

    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert get_response.status_code == 404


def test_delete_missing_task_returns_404(client):
    response = client.delete("/tasks/999")
    assert response.status_code == 404
