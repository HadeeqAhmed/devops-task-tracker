import os, socket
import psycopg2
from flask import Flask, request, redirect, render_template_string, abort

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

STYLE = """
<style>
  :root{--bg:#f3f4f8;--card:#fff;--ink:#1f2433;--muted:#6b7280;--brand:#4f46e5;--ok:#16a34a;--bad:#dc2626;--line:#e5e7eb}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
  .wrap{max-width:680px;margin:0 auto;padding:32px 16px}
  header{margin-bottom:20px}
  h1{margin:0 0 6px;font-size:28px}
  .meta{margin:0;color:var(--muted);font-size:14px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:16px;box-shadow:0 1px 3px rgba(0,0,0,.05)}
  .stats{display:flex;gap:12px}
  .stat{flex:1;text-align:center;padding:10px;border-radius:10px;background:var(--bg)}
  .stat b{display:block;font-size:22px}
  .stat span{font-size:12px;color:var(--muted)}
  form.row{display:flex;gap:8px}
  input[type=text]{flex:1;padding:10px 12px;border:1px solid var(--line);border-radius:8px;font-size:15px}
  button{padding:10px 18px;border:0;border-radius:8px;background:var(--brand);color:#fff;font-size:15px;cursor:pointer}
  button:hover{opacity:.9}
  ul{list-style:none;margin:0;padding:0}
  li.task{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 4px;border-bottom:1px solid var(--line)}
  li.task:last-child{border-bottom:0}
  li.task .title{flex:1;word-break:break-word}
  li.task.done .title{text-decoration:line-through;color:var(--muted)}
  .actions a{margin-left:10px;font-size:13px;color:var(--brand);text-decoration:none}
  .actions a.del{color:var(--bad)}
  .badge{font-size:11px;padding:2px 8px;border-radius:99px;background:#e0e7ff;color:var(--brand);margin-right:8px}
  .done .badge{background:#dcfce7;color:var(--ok)}
  .empty{text-align:center;color:var(--muted);margin:8px 0}
  .error{background:#fee2e2;color:var(--bad);padding:10px 12px;border-radius:8px;margin-bottom:16px}
  .back{display:inline-block;margin-top:12px;color:var(--muted);font-size:14px;text-decoration:none}
  @media(max-width:480px){form.row{flex-direction:column}}
</style>
"""

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DevOps Task Tracker</title>""" + STYLE + """</head>
<body><div class="wrap">
<header>
  <h1 id="page-title">DevOps Task Tracker</h1>
  <p class="meta">Served by instance: <b id="instance">{{ host }}</b></p>
</header>
{% if error %}<div class="error" id="db-error">Database not reachable</div>{% endif %}
<div class="card stats">
  <div class="stat"><b id="count-total">{{ total }}</b><span>Total</span></div>
  <div class="stat"><b id="count-open">{{ open_n }}</b><span>Open</span></div>
  <div class="stat"><b id="count-done">{{ done_n }}</b><span>Done</span></div>
</div>
<div class="card">
  <form class="row" method="post" action="/add">
    <input type="text" id="task-input" name="title" placeholder="What needs doing?" required>
    <button id="add-btn" type="submit">Add</button>
  </form>
</div>
<div class="card">
{% if tasks %}
  <ul id="task-list">
  {% for t in tasks %}
    <li class="task {{ 'done' if t[2] }}">
      <span class="title"><span class="badge">{{ 'Done' if t[2] else 'Open' }}</span>{{ t[1] }}</span>
      <span class="actions">
        <a href="/done/{{ t[0] }}">{{ 'Undo' if t[2] else 'Done' }}</a>
        <a href="/edit/{{ t[0] }}">Edit</a>
        <a class="del" href="/delete/{{ t[0] }}" onclick="return confirm('Delete this task?')">Delete</a>
      </span>
    </li>
  {% endfor %}
  </ul>
{% else %}
  <p class="empty">No tasks yet. Add your first one above.</p>
{% endif %}
</div>
</div></body></html>
"""

EDIT_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Edit Task</title>""" + STYLE + """</head>
<body><div class="wrap">
<header><h1 id="edit-title">Edit Task</h1></header>
<div class="card">
  <form class="row" method="post" action="/update/{{ task[0] }}">
    <input type="text" id="edit-input" name="title" value="{{ task[1] }}" required>
    <button id="save-btn" type="submit">Save</button>
  </form>
  <a class="back" href="/">&larr; Back to tasks</a>
</div>
</div></body></html>
"""

@app.route("/")
def index():
    try:
        tasks = db_run("SELECT id, title, done FROM tasks ORDER BY id", fetch=True)
        error = False
    except Exception:
        tasks, error = [], True
    done_n = sum(1 for t in tasks if t[2])
    return render_template_string(PAGE, tasks=tasks, error=error, host=socket.gethostname(),
                                  total=len(tasks), done_n=done_n, open_n=len(tasks) - done_n)

@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if title:
        db_run("INSERT INTO tasks(title) VALUES (%s)", (title,))
    return redirect("/")

@app.route("/edit/<int:i>")
def edit(i):
    rows = db_run("SELECT id, title FROM tasks WHERE id=%s", (i,), fetch=True)
    if not rows:
        abort(404)
    return render_template_string(EDIT_PAGE, task=rows[0])

@app.route("/update/<int:i>", methods=["POST"])
def update(i):
    title = request.form.get("title", "").strip()
    if title:
        db_run("UPDATE tasks SET title=%s WHERE id=%s", (title, i))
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
