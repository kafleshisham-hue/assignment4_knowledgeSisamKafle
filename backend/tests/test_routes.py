import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import db
import models


@pytest.fixture(autouse=True)
def use_temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(models, "get_connection", db.get_connection)
    db.init_db()


@pytest.fixture
def client(use_temp_db):
    import app as application
    application.app.config["TESTING"] = True
    with application.app.test_client() as c:
        yield c


def test_get_tasks_empty(client):
    res = client.get("/api/tasks")
    assert res.status_code == 200
    assert res.get_json() == []


def test_create_task(client):
    res = client.post("/api/tasks", json={"title": "Buy milk"})
    assert res.status_code == 201
    data = res.get_json()
    assert data["title"] == "Buy milk"
    assert data["completed"] == 0


def test_create_task_missing_title(client):
    res = client.post("/api/tasks", json={"description": "no title"})
    assert res.status_code == 400


def test_complete_task(client):
    create = client.post("/api/tasks", json={"title": "Do laundry"})
    task_id = create.get_json()["id"]
    res = client.put(f"/api/tasks/{task_id}", json={"completed": 1})
    assert res.status_code == 200
    assert res.get_json()["completed"] == 1


def test_update_nonexistent_task(client):
    res = client.put("/api/tasks/999", json={"completed": 1})
    assert res.status_code == 404


def test_delete_task(client):
    create = client.post("/api/tasks", json={"title": "Delete me"})
    task_id = create.get_json()["id"]
    res = client.delete(f"/api/tasks/{task_id}")
    assert res.status_code == 204


def test_delete_nonexistent_task(client):
    res = client.delete("/api/tasks/999")
    assert res.status_code == 404


def test_search_tasks(client):
    client.post("/api/tasks", json={"title": "Buy milk"})
    client.post("/api/tasks", json={"title": "Fix bug"})
    res = client.get("/api/tasks?q=milk")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "Buy milk"


def test_search_tasks_no_q_returns_all(client):
    client.post("/api/tasks", json={"title": "Task A"})
    client.post("/api/tasks", json={"title": "Task B"})
    res = client.get("/api/tasks")
    assert len(res.get_json()) == 2
