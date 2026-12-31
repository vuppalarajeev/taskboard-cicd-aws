
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


@pytest.fixture()
def client(tmp_path):
    database = tmp_path / "test_taskboard.db"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(database),
        }
    )
    with app.test_client() as test_client:
        yield test_client


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"TaskBoard" in response.data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_create_and_list_task(client):
    created = client.post(
        "/api/tasks",
        json={"title": "Build CI pipeline", "description": "Run tests and deploy"},
    )
    assert created.status_code == 201
    task = created.get_json()
    assert task["title"] == "Build CI pipeline"
    assert task["completed"] == 0

    listed = client.get("/api/tasks")
    assert listed.status_code == 200
    assert len(listed.get_json()) == 1


def test_create_task_requires_title(client):
    response = client.post("/api/tasks", json={"title": "   "})
    assert response.status_code == 400


def test_update_task_completion(client):
    created = client.post("/api/tasks", json={"title": "Write tests"})
    task_id = created.get_json()["id"]

    updated = client.patch(f"/api/tasks/{task_id}", json={"completed": True})
    assert updated.status_code == 200
    assert updated.get_json()["completed"] == 1


def test_delete_task(client):
    created = client.post("/api/tasks", json={"title": "Delete me"})
    task_id = created.get_json()["id"]

    deleted = client.delete(f"/api/tasks/{task_id}")
    assert deleted.status_code == 200
    assert client.get("/api/tasks").get_json() == []


def test_update_missing_task_returns_404(client):
    response = client.patch("/api/tasks/999", json={"completed": True})
    assert response.status_code == 404