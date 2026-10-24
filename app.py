import os, socket
import psycopg2
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("DB_NAME", "tasksdb"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "secret"),
        connect_timeout=3,
    )

def db_run(sql, params=(), fetch=False):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("CREATE TABLE IF NOT EXISTS tasks(id SERIAL PRIMARY KEY, title TEXT NOT NULL, done BOOLEAN DEFAULT FALSE)")
            cur.execute(sql, params)
            return cur.fetchall() if fetch else None
    finally:
        conn.close()

PAGE = """
<!doctype html><html><head><title>DevOps Task Tracker</title>
<style>body{font-family:sans-serif;max-width:600px;margin:40px auto}
li{margin:6px 0}.done{text-decoration:line-through;color:gray}</style></head>
<body>
<h1 id="page-title">DevOps Task Tracker</h1>
<p>Served by instance: <b id="instance">{{ host }}</b></p>
{% if error %}<p id="db-error" style="color:red">Database not reachable</p>{% endif %}
<form method="post" action="/add">
  <input id="task-input" name="title" placeholder="New task" required>
  <button id="add-btn" type="submit">Add</button>
</form>
<ul id="task-list">
{% for t in tasks %}
  <li class="{{ 'done' if t[2] }}">{{ t[1] }}
    <a href="/done/{{ t[0] }}">[done]</a> <a href="/delete/{{ t[0] }}">[delete]</a></li>
{% endfor %}
</ul></body></html>
"""

@app.route("/")
def index():
    try:
        tasks = db_run("SELECT id, title, done FROM tasks ORDER BY id", fetch=True)
        error = False
    except Exception:
        tasks, error = [], True
    return render_template_string(PAGE, tasks=tasks, error=error, host=socket.gethostname())

@app.route("/add", methods=["POST"])
def add():
    db_run("INSERT INTO tasks(title) VALUES (%s)", (request.form["title"],))
    return redirect("/")

@app.route("/done/<int:i>")
def done(i):
    db_run("UPDATE tasks SET done = NOT done WHERE id=%s", (i,))
    return redirect("/")

@app.route("/delete/<int:i>")
def delete(i):
    db_run("DELETE FROM tasks WHERE id=%s", (i,))
    return redirect("/")

@app.route("/health")
def health():
    return "OK", 200
