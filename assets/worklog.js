/* Work log — persists sessions in localStorage, paints onto calendar */
(function () {
  const form = document.getElementById("worklog-form");
  const tableBody = document.querySelector("[data-worklog-body]");
  const summary = document.querySelector("[data-worklog-summary]");
  if (!form || !tableBody) return;

  const key = form.dataset.storageKey || "ai-msc-worklog";
  const defaultCourse = form.dataset.course || "";

  function load() {
    try {
      return JSON.parse(localStorage.getItem(key) || "[]");
    } catch (_) {
      return [];
    }
  }

  function save(rows) {
    localStorage.setItem(key, JSON.stringify(rows));
    window.dispatchEvent(new CustomEvent("ai-msc-worklog-changed"));
  }

  function hoursTotal(rows) {
    return rows.reduce((s, r) => s + (parseFloat(r.hours) || 0), 0);
  }

  function withinDays(dateStr, n) {
    const d = new Date(dateStr + "T12:00:00");
    if (Number.isNaN(d.getTime())) return false;
    return (Date.now() - d.getTime()) / 86400000 <= n;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function render() {
    const rows = load()
      .slice()
      .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0));
    tableBody.replaceChildren();
    rows.forEach((r) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${r.date || ""}</td>
        <td>${escapeHtml(r.course || "")}</td>
        <td>${escapeHtml(r.title || "")}</td>
        <td class="hours">${r.hours || ""}</td>
        <td>${escapeHtml(r.notes || "")}</td>
        <td><button type="button" class="btn" data-id="${escapeHtml(r.id)}">Remove</button></td>`;
      tableBody.appendChild(tr);
    });
    tableBody.querySelectorAll("button[data-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        save(load().filter((r) => r.id !== btn.getAttribute("data-id")));
        render();
      });
    });
    if (summary) {
      const total = hoursTotal(rows);
      const week = rows.filter((r) => withinDays(r.date, 7));
      summary.innerHTML = `
        <div>Logged hours <strong>${total.toFixed(1)}</strong></div>
        <div>Sessions <strong>${rows.length}</strong></div>
        <div>Last 7 days <strong>${hoursTotal(week).toFixed(1)} h</strong></div>`;
    }
  }

  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    const fd = new FormData(form);
    const rows = load();
    rows.push({
      id: "w" + Date.now().toString(36),
      date: fd.get("date") || new Date().toISOString().slice(0, 10),
      course: fd.get("course") || defaultCourse,
      title: fd.get("title") || "Study session",
      hours: parseFloat(fd.get("hours") || "0") || 0,
      notes: fd.get("notes") || "",
    });
    save(rows);
    form.reset();
    if (form.elements.date) form.elements.date.value = new Date().toISOString().slice(0, 10);
    if (form.elements.course && defaultCourse) form.elements.course.value = defaultCourse;
    render();
  });

  const exportBtn = document.querySelector("[data-worklog-export]");
  exportBtn &&
    exportBtn.addEventListener("click", () => {
      const blob = new Blob([JSON.stringify(load(), null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = (defaultCourse || "ai-msc") + "-worklog.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });

  const clearBtn = document.querySelector("[data-worklog-clear]");
  clearBtn &&
    clearBtn.addEventListener("click", () => {
      if (confirm("Clear all work-log sessions stored in this browser?")) {
        save([]);
        render();
      }
    });

  if (form.elements.date && !form.elements.date.value) {
    form.elements.date.value = new Date().toISOString().slice(0, 10);
  }
  if (form.elements.course && defaultCourse) form.elements.course.value = defaultCourse;
  render();
})();
