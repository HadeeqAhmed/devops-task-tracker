"""API tests: every request goes frontend (nginx) -> backend (Flask) -> database."""
import pytest
import requests


@pytest.fixture
def task(base_url):
    res = requests.post(f"{base_url}/api/tasks", json={"title": "API test task", "priority": "high"}, timeout=10)
    assert res.status_code == 201
    created = res.json()
    yield created
    requests.delete(f"{base_url}/api/tasks/{created['id']}", timeout=10)


def test_status_reports_database_connected(base_url):
    res = requests.get(f"{base_url}/api/status", timeout=10)
    assert res.status_code == 200
    assert res.json()["database"] == "ok"


def test_created_task_is_listed(base_url, task):
    tasks = requests.get(f"{base_url}/api/tasks", timeout=10).json()["tasks"]
    assert task in tasks


def test_update_and_toggle(base_url, task):
    url = f"{base_url}/api/tasks/{task['id']}"
    updated = requests.put(url, json={"title": "Changed", "priority": "low", "due_date": "2026-12-23"}, timeout=10).json()
    assert (updated["title"], updated["priority"], updated["due_date"]) == ("Changed", "low", "2026-12-23")
    assert requests.patch(f"{url}/toggle", timeout=10).json()["done"] is True


def test_delete(base_url, task):
    url = f"{base_url}/api/tasks/{task['id']}"
    assert requests.delete(url, timeout=10).status_code == 204
    assert requests.delete(url, timeout=10).status_code == 404


@pytest.mark.parametrize("body", [
    {}, {"title": "   "}, {"title": 5}, {"title": "x" * 201},
    {"title": "x", "priority": "urgent"}, {"title": "x", "due_date": "tomorrow"},
])
def test_invalid_task_is_rejected(base_url, body):
    assert requests.post(f"{base_url}/api/tasks", json=body, timeout=10).status_code == 400
