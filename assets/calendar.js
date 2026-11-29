/* Unified academic calendar — loads data/calendar.json (+ optional work log) */
(function () {
  const root = document.getElementById("academic-calendar");
  if (!root) return;

  const src = root.dataset.src || "../data/calendar.json";
  const workKey = root.dataset.workKey || "";
  const monthLabel = root.querySelector("[data-cal-month]");
  const grid = root.querySelector("[data-cal-grid]");
  const list = root.querySelector("[data-cal-list]");
  const prevBtn = root.querySelector("[data-cal-prev]");
  const nextBtn = root.querySelector("[data-cal-next]");
  const todayBtn = root.querySelector("[data-cal-today]");

  let events = [];
  let cursor = new Date();
  cursor = new Date(cursor.getFullYear(), cursor.getMonth(), 1);

  function parseDate(s) {
    if (!s) return null;
    // Accept YYYY-MM-DD or Jalali labels stored as ISO gregorian
    const m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})/);
    if (!m) return null;
    return new Date(+m[1], +m[2] - 1, +m[3]);
  }

  function ymd(d) {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return `${y}-${m}-${day}`;
  }

  function loadWorkEvents() {
    if (!workKey) return [];
    try {
      const raw = JSON.parse(localStorage.getItem(workKey) || "[]");
      return raw.map((w) => ({
        date: w.date,
        title: w.title || "Work session",
        type: "work",
        href: "#worklog",
        course: w.course || "",
      }));
    } catch (_) {
      return [];
    }
  }

  function monthName(d) {
    return d.toLocaleString("en", { month: "long", year: "numeric" });
  }

  function eventsOn(day) {
    const key = ymd(day);
    return events.filter((e) => e.date === key);
  }

  function render() {
    if (monthLabel) monthLabel.textContent = monthName(cursor);
    if (!grid) return;
    grid.replaceChildren();

    ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].forEach((d) => {
      const el = document.createElement("div");
      el.className = "cal-dow";
      el.textContent = d;
      grid.appendChild(el);
    });

    const year = cursor.getFullYear();
    const month = cursor.getMonth();
    const first = new Date(year, month, 1);
    const startPad = first.getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const today = ymd(new Date());

    for (let i = 0; i < startPad; i++) {
      const cell = document.createElement("div");
      cell.className = "cal-cell muted";
      grid.appendChild(cell);
    }

    for (let day = 1; day <= daysInMonth; day++) {
      const d = new Date(year, month, day);
      const cell = document.createElement("div");
      cell.className = "cal-cell";
      const key = ymd(d);
      if (key === today) cell.classList.add("today");
      const num = document.createElement("div");
      num.className = "cal-daynum";
      num.textContent = String(day);
      cell.appendChild(num);
      eventsOn(d).slice(0, 3).forEach((ev) => {
        const a = document.createElement(ev.href ? "a" : "span");
        a.className = "cal-chip " + (ev.type || "");
        a.textContent = ev.title;
        if (ev.href) a.href = ev.href;
        if (ev.title) a.title = (ev.course ? ev.course + " · " : "") + ev.title;
        cell.appendChild(a);
      });
      const more = eventsOn(d).length - 3;
      if (more > 0) {
        const m = document.createElement("span");
        m.className = "cal-chip";
        m.textContent = "+" + more + " more";
        cell.appendChild(m);
      }
      grid.appendChild(cell);
    }

    if (list) {
      const upcoming = events
        .filter((e) => e.date >= today)
        .sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0))
        .slice(0, 18);
      list.replaceChildren();
      if (!upcoming.length) {
        const li = document.createElement("li");
        li.innerHTML = '<span class="when">—</span><span>No upcoming dated items in the catalog.</span>';
        list.appendChild(li);
        return;
      }
      upcoming.forEach((ev) => {
        const li = document.createElement("li");
        const when = document.createElement("span");
        when.className = "when";
        when.textContent = ev.date + (ev.type ? " · " + ev.type : "");
        const body = document.createElement("span");
        if (ev.href) {
          const a = document.createElement("a");
          a.href = ev.href;
          a.textContent = (ev.course ? ev.course + " — " : "") + ev.title;
          body.appendChild(a);
        } else {
          body.textContent = (ev.course ? ev.course + " — " : "") + ev.title;
        }
        if (ev.note) {
          body.appendChild(document.createTextNode(" — " + ev.note));
        }
        li.append(when, body);
        list.appendChild(li);
      });
    }
  }

  function merge() {
    events = (window.__CAL_EVENTS__ || []).concat(loadWorkEvents());
    render();
  }

  prevBtn && prevBtn.addEventListener("click", () => {
    cursor = new Date(cursor.getFullYear(), cursor.getMonth() - 1, 1);
    render();
  });
  nextBtn && nextBtn.addEventListener("click", () => {
    cursor = new Date(cursor.getFullYear(), cursor.getMonth() + 1, 1);
    render();
  });
  todayBtn && todayBtn.addEventListener("click", () => {
    const n = new Date();
    cursor = new Date(n.getFullYear(), n.getMonth(), 1);
    render();
  });

  window.addEventListener("ai-msc-worklog-changed", merge);

  fetch(src, { cache: "no-store" })
    .then((r) => {
      if (!r.ok) throw new Error("calendar " + r.status);
      return r.json();
    })
    .then((data) => {
      window.__CAL_EVENTS__ = (data.events || []).map((e) => ({
        date: e.date,
        title: e.title,
        type: e.type || "deadline",
        href: e.href || "",
        note: e.note || "",
        course: e.course || data.course || "",
      }));
      merge();
    })
    .catch((err) => {
      console.error(err);
      window.__CAL_EVENTS__ = [];
      merge();
      if (monthLabel) monthLabel.textContent = "Calendar unavailable";
    });
})();
