const STORAGE_KEY = "masters-tracker-status";

const list = document.getElementById("list");
const template = document.getElementById("rowTemplate");
const tabs = document.querySelectorAll(".tab");
const statusFilter = document.getElementById("statusFilter");
const showOverdue = document.getElementById("showOverdue");
const countEl = document.getElementById("count");

let rows = [];
let activeCategory = "engineering";

function loadStatuses() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || {};
  } catch {
    return {};
  }
}

function saveStatus(id, status) {
  const statuses = loadStatuses();
  statuses[id] = status;
  localStorage.setItem(STORAGE_KEY, JSON.stringify(statuses));
}

function urgency(deadline, status) {
  if (status === "submitted" || status === "accepted" || status === "rejected") {
    return "done";
  }
  if (deadline === null) return "rolling";
  const days = (new Date(deadline) - new Date(new Date().toDateString())) / 86400000;
  if (days < 0) return "overdue";
  if (days <= 14) return "urgent";
  return "upcoming";
}

function formatDate(iso) {
  if (iso === null) return "Rolling / no fixed deadline";
  return new Date(iso + "T00:00:00").toLocaleDateString(undefined, {
    day: "numeric", month: "short", year: "numeric",
  });
}

function render() {
  const statuses = loadStatuses();
  const status = statusFilter.value;

  const visible = rows
    .map((r) => ({ ...r, status: statuses[r.id] || "not_started" }))
    .map((r) => ({ ...r, urgency: urgency(r.deadline, r.status) }))
    .filter((r) => r.category === activeCategory)
    .filter((r) => (status === "all" || r.status === status))
    .filter((r) => showOverdue.checked || r.urgency !== "overdue")
    .sort((a, b) => (a.deadline ?? "9999").localeCompare(b.deadline ?? "9999"));

  list.innerHTML = "";
  countEl.textContent = `${visible.length} of ${rows.length} universities`;

  if (visible.length === 0) {
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = "No universities match these filters.";
    list.appendChild(empty);
    return;
  }

  for (const r of visible) {
    const node = template.content.cloneNode(true);
    const card = node.querySelector(".card");
    const level = r.urgency;
    card.classList.add(`status-${r.status}`);

    node.querySelector(".date").textContent = formatDate(r.deadline);
    const badge = node.querySelector(".badge");
    badge.textContent = level;
    badge.classList.add(level);

    node.querySelector(".university").textContent = r.university;
    node.querySelector(".programme").textContent = r.programme;
    node.querySelector(".window").textContent = r.window;
    node.querySelector(".notes").textContent = r.notes;
    node.querySelector(".req-link").href = r.requirements_url;

    const select = node.querySelector(".status-select");
    select.value = r.status;
    select.addEventListener("change", () => {
      saveStatus(r.id, select.value);
      render();
    });

    list.appendChild(node);
  }
}

for (const tab of tabs) {
  tab.addEventListener("click", () => {
    activeCategory = tab.dataset.category;
    for (const t of tabs) t.classList.toggle("active", t === tab);
    render();
  });
}

statusFilter.addEventListener("change", render);
showOverdue.addEventListener("change", render);

fetch("data.json")
  .then((res) => res.json())
  .then((data) => {
    rows = data;
    render();
  });

// Registering sw.js lets any previously-installed worker discover the
// kill-switch version and unregister itself (see sw.js). Once no worker
// is registered anymore, this call is a no-op forever.
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}
