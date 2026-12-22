function show(name, ok, detail) {
  const state = document.getElementById(name + "-state");
  state.textContent = ok ? "Connected" : "Not reachable";
  state.className = "state " + (ok ? "ok" : "bad");
  document.getElementById(name + "-detail").textContent = detail;
}

async function check() {
  const health = await fetch("/api/health").catch(() => null);
  const backendUp = Boolean(health && health.ok);
  const res = backendUp ? await fetch("/api/status").catch(() => null) : null;
  const info = res && res.ok ? await res.json() : null;
  show("backend", backendUp, info ? "Instance " + info.backend_instance : "");
  show("database", Boolean(info), info ? `PostgreSQL ${info.database_version}, ${info.tasks} tasks stored` : "");
}

check();
