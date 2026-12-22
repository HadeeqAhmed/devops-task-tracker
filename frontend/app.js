const $ = (id) => document.getElementById(id);
let tasks = [];
let filter = "all";
let editingId = null;

async function api(method, path, body) {
  const res = await fetch("/api" + path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return null;
  // nginx answers with HTML, not JSON, when the backend is down.
  const data = await res.json().catch(() => ({ error: "Backend not reachable" }));
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

// Runs an action, then reloads the list. Any failure is shown at the top of the page.
async function run(action) {
  try {
    if (action) await action();
    const data = await api("GET", "/tasks");
    tasks = data.tasks;
    $("instance").textContent = data.instance;
    $("error").hidden = true;
  } catch (err) {
    $("error").textContent = err.message;
    $("error").hidden = false;
  }
  render();
}

function element(tag, className, text) {
  const el = document.createElement(tag);
  el.className = className;
  el.textContent = text; // textContent, never innerHTML, so titles cannot inject HTML
  return el;
}

function actionButton(label, onClick, extra = "") {
  const btn = element("button", "link " + extra, label);
  btn.type = "button";
  btn.addEventListener("click", onClick);
  return btn;
}

function taskRow(task) {
  const li = element("li", task.done ? "task done" : "task", "");
  li.append(
    element("span", "badge " + task.priority, task.priority),
    element("span", "title", task.title),
  );
  if (task.due_date) li.append(element("span", "due", "Due " + task.due_date));
  const actions = element("span", "actions", "");
  actions.append(
    actionButton(task.done ? "Undo" : "Done", () => run(() => api("PATCH", `/tasks/${task.id}/toggle`))),
    actionButton("Edit", () => startEdit(task)),
    actionButton("Delete", () => {
      if (!confirm("Delete this task?")) return;
      if (editingId === task.id) stopEdit();
      run(() => api("DELETE", `/tasks/${task.id}`));
    }, "del"),
  );
  li.append(actions);
  return li;
}

function render() {
  const done = tasks.filter((t) => t.done).length;
  $("count-total").textContent = tasks.length;
  $("count-open").textContent = tasks.length - done;
  $("count-done").textContent = done;

  const search = $("search-input").value.trim().toLowerCase();
  const visible = tasks.filter((t) =>
    (filter === "all" || (filter === "done") === t.done) && t.title.toLowerCase().includes(search));
  $("task-list").replaceChildren(...visible.map(taskRow));
  $("empty").hidden = visible.length > 0;
  $("empty").textContent = tasks.length ? "No tasks match." : "No tasks yet. Add your first one above.";
}

function startEdit(task) {
  editingId = task.id;
  $("task-input").value = task.title;
  $("priority-input").value = task.priority;
  $("due-input").value = task.due_date || "";
  $("add-btn").textContent = "Save";
  $("cancel-btn").hidden = false;
  $("task-input").focus();
}

function stopEdit() {
  editingId = null;
  $("task-form").reset();
  $("add-btn").textContent = "Add";
  $("cancel-btn").hidden = true;
}

$("task-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const body = {
    title: $("task-input").value,
    priority: $("priority-input").value,
    due_date: $("due-input").value || null,
  };
  run(async () => {
    if (editingId === null) await api("POST", "/tasks", body);
    else await api("PUT", `/tasks/${editingId}`, body);
    stopEdit();
  });
});
$("cancel-btn").addEventListener("click", stopEdit);
$("search-input").addEventListener("input", render);
document.querySelectorAll("[data-filter]").forEach((btn) => btn.addEventListener("click", () => {
  filter = btn.dataset.filter;
  document.querySelectorAll("[data-filter]").forEach((b) => b.classList.toggle("active", b === btn));
  render();
}));

run();
