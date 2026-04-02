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


def test_create_task_returns_task():
    task = models.create_task("Buy milk")
    assert task["id"] is not None
    assert task["title"] == "Buy milk"
    assert task["completed"] == 0


def test_create_task_with_all_fields():
    task = models.create_task("Write report", description="Q1 summary", due_date="2026-04-10")
    assert task["description"] == "Q1 summary"
    assert task["due_date"] == "2026-04-10"


def test_get_all_tasks_empty():
    assert models.get_all_tasks() == []


def test_get_all_tasks_returns_all():
    models.create_task("Task A")
    models.create_task("Task B")
    tasks = models.get_all_tasks()
    assert len(tasks) == 2


def test_update_task_marks_complete():
    task = models.create_task("Fix bug")
    updated = models.update_task(task["id"], completed=1)
    assert updated["completed"] == 1


def test_update_task_returns_none_for_missing():
    result = models.update_task(999, completed=1)
    assert result is None


def test_delete_task_removes_it():
    task = models.create_task("Temp task")
    assert models.delete_task(task["id"]) is True
    assert models.get_task(task["id"]) is None


def test_delete_task_returns_false_for_missing():
    assert models.delete_task(999) is False


def test_search_tasks_by_title():
    models.create_task("Buy milk")
    models.create_task("Fix bug")
    results = models.search_tasks("milk")
    assert len(results) == 1
    assert results[0]["title"] == "Buy milk"


def test_search_tasks_by_description():
    models.create_task("Task A", description="urgent priority")
    models.create_task("Task B", description="low priority")
    results = models.search_tasks("urgent")
    assert len(results) == 1
    assert results[0]["title"] == "Task A"


def test_search_tasks_case_insensitive():
    models.create_task("Buy Milk")
    results = models.search_tasks("milk")
    assert len(results) == 1


def test_search_tasks_no_match():
    models.create_task("Buy milk")
    assert models.search_tasks("xyz") == []


def test_search_tasks_empty_query_returns_all():
    models.create_task("Task A")
    models.create_task("Task B")
    assert len(models.search_tasks("")) == 2
