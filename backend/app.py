"""DevOps Task Tracker - backend REST API (Flask + PostgreSQL)."""
import os
import socket
from datetime import date

import psycopg2
from flask import Flask, jsonify, request
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

PRIORITIES = ("low", "medium", "high")
COLUMNS = "id, title, priority, due_date, done"


def db_run(sql, params=()):
    """Run one SQL statement and return the resulting rows as dictionaries."""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "database"),
        dbname=os.getenv("DB_NAME", "tasksdb"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
    )
    try:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def to_json(row):
    task = dict(row)
    task["due_date"] = task["due_date"].isoformat() if task["due_date"] else None
    return task


def read_task(body):
    """Validate the request body. Returns (task fields, error message)."""
    if not isinstance(body, dict):
        return None, "A JSON object is required"
    title = body.get("title")
    if not isinstance(title, str) or not title.strip():
        return None, "Title is required"
    title = title.strip()
    if len(title) > 200:
        return None, "Title must be 200 characters or fewer"
    priority = body.get("priority", "medium")
    if priority not in PRIORITIES:
        return None, "Priority must be low, medium or high"
    due = body.get("due_date") or None
    if due is not None:
        try:
            due = date.fromisoformat(due)
        except (TypeError, ValueError):
            return None, "Due date must be in YYYY-MM-DD format"
    return (title, priority, due), None


@app.errorhandler(psycopg2.OperationalError)
def database_down(_error):
    return jsonify(error="Database not reachable"), 503


@app.get("/api/health")
def health():
    """Liveness: the API process is up. Does not touch the database."""
    return jsonify(status="ok")


@app.get("/api/status")
def status():
    """Readiness: the API can also reach the database."""
    row = db_run("SELECT split_part(version(), ' ', 2) AS version, COUNT(*) AS tasks FROM tasks")[0]
    return jsonify(
        backend="ok",
        backend_instance=socket.gethostname(),
        database="ok",
        database_version=row["version"],
        tasks=row["tasks"],
    )


@app.get("/api/tasks")
def list_tasks():
    rows = db_run(f"SELECT {COLUMNS} FROM tasks ORDER BY id")
    return jsonify(instance=socket.gethostname(), tasks=[to_json(r) for r in rows])


@app.post("/api/tasks")
def add_task():
    fields, error = read_task(request.get_json(silent=True))
    if error:
        return jsonify(error=error), 400
    rows = db_run(
        f"INSERT INTO tasks (title, priority, due_date) VALUES (%s, %s, %s) RETURNING {COLUMNS}",
        fields,
    )
    return jsonify(to_json(rows[0])), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    fields, error = read_task(request.get_json(silent=True))
    if error:
        return jsonify(error=error), 400
    rows = db_run(
        f"UPDATE tasks SET title=%s, priority=%s, due_date=%s WHERE id=%s RETURNING {COLUMNS}",
        (*fields, task_id),
    )
    return (jsonify(to_json(rows[0])), 200) if rows else (jsonify(error="Task not found"), 404)


@app.patch("/api/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    rows = db_run(f"UPDATE tasks SET done = NOT done WHERE id=%s RETURNING {COLUMNS}", (task_id,))
    return (jsonify(to_json(rows[0])), 200) if rows else (jsonify(error="Task not found"), 404)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    rows = db_run("DELETE FROM tasks WHERE id=%s RETURNING id", (task_id,))
    return ("", 204) if rows else (jsonify(error="Task not found"), 404)
